import json
import subprocess
from pathlib import Path

import dojo
import retro_engine as re


def _manifest() -> list[dict]:
    white_use_cases = [f"use_case_{index:02d}" for index in range(1, 11)]
    common = {
        "belt": "white",
        "governing_principle": "Shoshin",
        "difficulty": "Easy",
        "rep_count": 10,
        "use_cases": white_use_cases,
        "scroll_quote": "Discipline is repetition with awareness.",
        "concept_explanation": "Concept panel text.",
        "security_context": "Context panel text.",
        "code_breakdown": "Breakdown panel text.",
        "stub_template": "print(____)",
    }
    return [
        {
            **common,
            "id": "white_001",
            "order": 1,
            "title": "For Loops",
            "concept_title": "For Loops",
            "recall_kata_id": None,
            "recall_concept": None,
            "retro_prompt": None,
            "retro_expected_output": None,
        },
        {
            **common,
            "id": "white_002",
            "order": 2,
            "title": "While Loops",
            "concept_title": "While Loops",
            "recall_kata_id": "white_001",
            "recall_concept": "For Loops",
            "retro_prompt": (
                "From memory, write a loop over [22, 80, 443] and print "
                "'Port: <number>' on each line."
            ),
            "retro_expected_output": "Port: 22\nPort: 80\nPort: 443",
        },
    ]


def _progress(manifest: list[dict]) -> dict:
    now = "2026-02-16T09:00:00"
    progress = {
        "student": {
            "current_belt": "white",
            "current_kata": "white_001",
            "total_reps_completed": 0,
            "total_kata_completed": 0,
            "streak": 0,
            "best_streak": 0,
            "last_session": now,
            "dojo_started": now,
        },
        "belts": {
            "white": {
                "status": "in_progress",
                "stripes_earned": 0,
                "graduated": False,
                "graduation_randori_score": None,
                "unlocked_at": now,
                "graduated_at": None,
            }
        },
        "kata": {},
        "reps": {},
    }

    for kata in manifest:
        progress["kata"][kata["id"]] = {
            "retro_passed": kata["recall_kata_id"] is None,
            "retro_attempts": 0,
            "current_rep": 0,
            "highest_pass": 0,
            "completed": False,
            "started_at": None,
            "completed_at": None,
        }
        for rep_num in range(1, int(kata["rep_count"]) + 1):
            rep_id = f"{kata['id']}_{rep_num:02d}"
            progress["reps"][rep_id] = {
                "completed": False,
                "pass": 0,
                "attempts": 0,
                "first_completed": None,
                "last_completed": None,
                "next_review": None,
                "clean_streak": 0,
                "notes": "",
            }
    return progress


def _setup_env(tmp_path: Path, monkeypatch) -> tuple[Path, Path, Path]:
    manifest = _manifest()
    progress = _progress(manifest)

    manifest_path = tmp_path / "kata_manifest.json"
    progress_path = tmp_path / "progress.json"
    retro_temp_dir = tmp_path / "retro_temp"
    retro_temp_dir.mkdir(parents=True, exist_ok=True)

    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    progress_path.write_text(json.dumps(progress, indent=2), encoding="utf-8")

    monkeypatch.setattr(re, "MANIFEST_PATH", manifest_path)
    monkeypatch.setattr(re, "PROGRESS_PATH", progress_path)
    monkeypatch.setattr(re, "RETRO_TEMP_DIR", retro_temp_dir)

    monkeypatch.setattr(dojo, "MANIFEST_PATH", manifest_path)
    monkeypatch.setattr(dojo, "PROGRESS_PATH", progress_path)
    monkeypatch.setattr(dojo, "RETRO_TEMP_DIR", retro_temp_dir)

    return manifest_path, progress_path, retro_temp_dir


def test_evaluate_retro_pass_updates_progress_and_cleans_temp(
    tmp_path: Path, monkeypatch
) -> None:
    _, progress_path, retro_temp_dir = _setup_env(tmp_path, monkeypatch)

    code = "\n".join(
        [
            "ports = [22, 80, 443]",
            "for port in ports:",
            "    print(f'Port: {port}')",
        ]
    )
    result = re.evaluate_retro("white_002", code)
    assert result["passed"] is True
    assert "RETRO passed" in result["message"]

    progress = json.loads(progress_path.read_text(encoding="utf-8"))
    assert progress["kata"]["white_002"]["retro_passed"] is True
    assert progress["kata"]["white_002"]["retro_attempts"] == 1
    assert not (retro_temp_dir / "white_002_retro.py").exists()


def test_evaluate_retro_fail_then_pass_counts_attempts(
    tmp_path: Path, monkeypatch
) -> None:
    _, progress_path, _ = _setup_env(tmp_path, monkeypatch)

    fail_result = re.evaluate_retro("white_002", "print('nope')")
    assert fail_result["passed"] is False
    assert fail_result["message"] == "Memory incomplete. Try again."

    first_progress = json.loads(progress_path.read_text(encoding="utf-8"))
    assert first_progress["kata"]["white_002"]["retro_passed"] is False
    assert first_progress["kata"]["white_002"]["retro_attempts"] == 1

    pass_code = "for p in [22, 80, 443]:\n    print(f'Port: {p}')\n"
    pass_result = re.evaluate_retro("white_002", pass_code)
    assert pass_result["passed"] is True

    second_progress = json.loads(progress_path.read_text(encoding="utf-8"))
    assert second_progress["kata"]["white_002"]["retro_passed"] is True
    assert second_progress["kata"]["white_002"]["retro_attempts"] == 2


def test_evaluate_retro_timeout_is_retryable_and_cleans_temp(
    tmp_path: Path, monkeypatch
) -> None:
    _, progress_path, retro_temp_dir = _setup_env(tmp_path, monkeypatch)

    def _timeout(*_args, **_kwargs):
        raise subprocess.TimeoutExpired(cmd="python", timeout=10)

    monkeypatch.setattr(re.subprocess, "run", _timeout)
    result = re.evaluate_retro("white_002", "while True:\n    pass\n")

    assert result["passed"] is False
    assert result["message"] == "Memory incomplete. Try again."

    progress = json.loads(progress_path.read_text(encoding="utf-8"))
    assert progress["kata"]["white_002"]["retro_passed"] is False
    assert progress["kata"]["white_002"]["retro_attempts"] == 1
    assert not (retro_temp_dir / "white_002_retro.py").exists()


def test_kata_route_enforces_retro_gate_and_unlocks_on_pass(
    tmp_path: Path, monkeypatch
) -> None:
    _setup_env(tmp_path, monkeypatch)
    app = dojo.create_app()
    app.config["TESTING"] = True
    client = app.test_client()

    white001 = client.get("/kata/white_001")
    assert white001.status_code == 200

    white002 = client.get("/kata/white_002")
    assert white002.status_code == 302
    assert white002.headers["Location"].endswith("/kata/white_002/retro")

    submit = client.post(
        "/kata/white_002/retro",
        json={"code": "for p in [22, 80, 443]:\n    print(f'Port: {p}')\n"},
    )
    assert submit.status_code == 200
    payload = submit.get_json()
    assert payload["passed"] is True

    unlocked = client.get("/kata/white_002")
    assert unlocked.status_code == 200


def test_retro_get_for_white_001_redirects_to_kata(tmp_path: Path, monkeypatch) -> None:
    _setup_env(tmp_path, monkeypatch)
    app = dojo.create_app()
    app.config["TESTING"] = True
    client = app.test_client()

    response = client.get("/kata/white_001/retro")
    assert response.status_code == 302
    assert response.headers["Location"].endswith("/kata/white_001")
