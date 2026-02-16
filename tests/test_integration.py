import json
import subprocess
from datetime import datetime, timedelta
from pathlib import Path

import dojo
import progress_engine as pe
import retro_engine as re


def _white_kata_manifest() -> list[dict]:
    kata_entries: list[dict] = []
    for index in range(1, 11):
        kata_id = f"white_{index:03d}"
        use_cases = [f"use_case_{rep:02d}" for rep in range(1, 11)]
        recall_kata_id = None if index == 1 else "white_001"
        kata_entries.append(
            {
                "id": kata_id,
                "belt": "white",
                "order": index,
                "title": f"Kata {index:03d}",
                "concept_title": f"Concept {index:03d}",
                "governing_principle": "Shoshin",
                "difficulty": "Easy",
                "rep_count": 10,
                "use_cases": use_cases,
                "scroll_quote": "Discipline through repetition.",
                "concept_explanation": "Concept panel text.",
                "security_context": "Security context text.",
                "code_breakdown": "Breakdown text.",
                "stub_template": "print(____)",
                "recall_kata_id": recall_kata_id,
                "recall_concept": "For Loops" if recall_kata_id else None,
                "retro_prompt": "Print 'retro pass'" if recall_kata_id else None,
                "retro_expected_output": "retro pass" if recall_kata_id else None,
            }
        )

    kata_entries.append(
        {
            "id": "yellow_001",
            "belt": "yellow",
            "order": 1,
            "title": "Yellow Intro",
            "concept_title": "Functions",
            "governing_principle": "Nintai",
            "difficulty": "Easy",
            "rep_count": 10,
            "use_cases": [f"yellow_case_{rep:02d}" for rep in range(1, 11)],
            "scroll_quote": "Perseverance turns repetition into strength.",
            "concept_explanation": "Yellow concept panel text.",
            "security_context": "Yellow security context text.",
            "code_breakdown": "Yellow breakdown text.",
            "stub_template": "print(____)",
            "recall_kata_id": "white_010",
            "recall_concept": "Fix This Code",
            "retro_prompt": "Print 'retro pass'",
            "retro_expected_output": "retro pass",
        }
    )
    return kata_entries


def _rep_paths(
    root: Path, solutions_dir: Path, belt_dirs: dict[str, str], manifest: list[dict]
) -> dict[str, tuple[Path, Path]]:
    paths: dict[str, tuple[Path, Path]] = {}
    for kata in manifest:
        kata_folder = dojo._kata_folder_name(kata)
        for rep_number, use_case in enumerate(kata["use_cases"], start=1):
            rep_id = f"{kata['id']}_{rep_number:02d}"
            rep_path = (
                root
                / belt_dirs[kata["belt"]]
                / kata_folder
                / dojo._rep_file_name(rep_number, use_case)
            )
            solution_path = (
                solutions_dir
                / belt_dirs[kata["belt"]]
                / kata_folder
                / dojo._solution_file_name(rep_number, use_case)
            )
            paths[rep_id] = (rep_path, solution_path)
    return paths


def _write_script(path: Path, code: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(code, encoding="utf-8")


def _build_temp_dojo(tmp_path: Path, monkeypatch) -> dict:
    root = tmp_path / "dojo_workspace"
    root.mkdir(parents=True, exist_ok=True)
    solutions_dir = root / "solutions"
    retro_temp_dir = root / "retro_temp"
    practice_log = root / "practice_log.md"
    manifest_path = root / "kata_manifest.json"
    progress_path = root / "progress.json"
    belt_dirs = {"white": "01_white_belt", "yellow": "02_yellow_belt"}
    manifest = _white_kata_manifest()

    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    practice_log.write_text("", encoding="utf-8")
    retro_temp_dir.mkdir(parents=True, exist_ok=True)

    monkeypatch.setattr(dojo, "PROJECT_ROOT", root)
    monkeypatch.setattr(dojo, "SOLUTIONS_DIR", solutions_dir)
    monkeypatch.setattr(dojo, "RETRO_TEMP_DIR", retro_temp_dir)
    monkeypatch.setattr(dojo, "MANIFEST_PATH", manifest_path)
    monkeypatch.setattr(dojo, "PROGRESS_PATH", progress_path)
    monkeypatch.setattr(dojo, "PRACTICE_LOG_PATH", practice_log)
    monkeypatch.setattr(dojo, "BELT_DIRS", belt_dirs)

    monkeypatch.setattr(pe, "MANIFEST_PATH", manifest_path)
    monkeypatch.setattr(pe, "PROGRESS_PATH", progress_path)
    monkeypatch.setattr(re, "MANIFEST_PATH", manifest_path)
    monkeypatch.setattr(re, "PROGRESS_PATH", progress_path)
    monkeypatch.setattr(re, "RETRO_TEMP_DIR", retro_temp_dir)

    progress = dojo.build_initial_progress()
    progress, _ = dojo._ensure_progress_shape(progress, manifest)
    progress_path.write_text(json.dumps(progress, indent=2), encoding="utf-8")

    paths = _rep_paths(root, solutions_dir, belt_dirs, manifest)

    white_kata_ids = [f"white_{index:03d}" for index in range(1, 11)]
    for kata_id in white_kata_ids:
        for rep_number in range(1, 4):
            rep_id = f"{kata_id}_{rep_number:02d}"
            rep_path, solution_path = paths[rep_id]
            code = f"print('{rep_id}')\n"
            _write_script(rep_path, code)
            _write_script(solution_path, code)

    for rep_number in (4, 5, 6, 10):
        rep_id = f"white_001_{rep_number:02d}"
        rep_path, solution_path = paths[rep_id]
        code = f"print('{rep_id}')\n"
        _write_script(rep_path, code)
        _write_script(solution_path, code)

    dojo.RANDORI_SESSIONS.clear()
    app = dojo.create_app()
    app.config["TESTING"] = True
    return {
        "app": app,
        "client": app.test_client(),
        "manifest": manifest,
        "progress_path": progress_path,
        "practice_log": practice_log,
        "paths": paths,
        "root": root,
    }


def _load_progress(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def _save_progress(path: Path, payload: dict) -> None:
    path.write_text(json.dumps(payload, indent=2), encoding="utf-8")


def test_full_kata_flow_open_kata_evaluate_pass_updates_progress(tmp_path: Path, monkeypatch) -> None:
    env = _build_temp_dojo(tmp_path, monkeypatch)
    client = env["client"]

    home = client.get("/")
    assert home.status_code == 200
    assert "CyberBushido Dojo" in home.get_data(as_text=True)

    kata = client.get("/kata/white_001")
    assert kata.status_code == 200

    result = client.post("/rep/white_001_01/evaluate", json={})
    payload = result.get_json()
    assert result.status_code == 200
    assert payload["state"] == "PASS"

    progress = _load_progress(env["progress_path"])
    rep_state = progress["reps"]["white_001_01"]
    assert rep_state["completed"] is True
    assert rep_state["attempts"] == 1
    assert rep_state["next_review"] is not None
    assert progress["student"]["streak"] == 1
    assert progress["kata"]["white_001"]["current_rep"] >= 1


def test_retro_flow_fail_then_pass_unlocks_kata(tmp_path: Path, monkeypatch) -> None:
    env = _build_temp_dojo(tmp_path, monkeypatch)
    client = env["client"]

    gated = client.get("/kata/white_002")
    assert gated.status_code == 302
    assert gated.headers["Location"].endswith("/kata/white_002/retro")

    retro_page = client.get("/kata/white_002/retro")
    assert retro_page.status_code == 200

    fail = client.post("/kata/white_002/retro", json={"code": "print('wrong')"})
    assert fail.status_code == 200
    assert fail.get_json()["passed"] is False

    passed = client.post("/kata/white_002/retro", json={"code": "print('retro pass')"})
    assert passed.status_code == 200
    assert passed.get_json()["passed"] is True

    unlocked = client.get("/kata/white_002")
    assert unlocked.status_code == 200

    scroll = client.get("/kata/white_002/scroll")
    assert scroll.status_code == 200


def test_fail_flow_then_pass_resumes_streak_at_one(tmp_path: Path, monkeypatch) -> None:
    env = _build_temp_dojo(tmp_path, monkeypatch)
    client = env["client"]
    rep_path, _ = env["paths"]["white_001_02"]

    _write_script(rep_path, "print('wrong-output')\n")
    fail = client.post("/rep/white_001_02/evaluate", json={})
    assert fail.status_code == 200
    assert fail.get_json()["state"] == "FAIL"

    progress_after_fail = _load_progress(env["progress_path"])
    assert progress_after_fail["student"]["streak"] == 0

    _write_script(rep_path, "print('white_001_02')\n")
    passed = client.post("/rep/white_001_02/evaluate", json={})
    assert passed.status_code == 200
    assert passed.get_json()["state"] == "PASS"

    progress_after_pass = _load_progress(env["progress_path"])
    assert progress_after_pass["student"]["streak"] == 1


def test_evaluation_edge_cases_incomplete_timeout_and_error(tmp_path: Path, monkeypatch) -> None:
    env = _build_temp_dojo(tmp_path, monkeypatch)
    client = env["client"]

    rep3_path, _ = env["paths"]["white_001_03"]
    rep4_path, _ = env["paths"]["white_001_04"]
    rep5_path, _ = env["paths"]["white_001_05"]

    _write_script(rep3_path, "value = ____\nprint(value)\n")
    _write_script(rep4_path, "while True:\n    pass\n")
    _write_script(rep5_path, "1/0\n")

    incomplete = client.post("/rep/white_001_03/evaluate", json={})
    assert incomplete.status_code == 200
    assert incomplete.get_json()["state"] == "INCOMPLETE"

    timeout = client.post("/rep/white_001_04/evaluate", json={})
    assert timeout.status_code == 200
    assert timeout.get_json()["state"] == "TIMEOUT"

    crashed = client.post("/rep/white_001_05/evaluate", json={})
    crash_payload = crashed.get_json()
    assert crashed.status_code == 200
    assert crash_payload["state"] == "ERROR"
    assert "ZeroDivisionError" in crash_payload["stderr"]


def test_stripe_calculation_after_reps_1_to_3_across_all_white_kata(
    tmp_path: Path, monkeypatch
) -> None:
    env = _build_temp_dojo(tmp_path, monkeypatch)
    client = env["client"]

    for kata_index in range(1, 11):
        kata_id = f"white_{kata_index:03d}"
        for rep_number in range(1, 4):
            rep_id = f"{kata_id}_{rep_number:02d}"
            response = client.post(f"/rep/{rep_id}/evaluate", json={})
            assert response.status_code == 200
            assert response.get_json()["state"] == "PASS"

    progress = _load_progress(env["progress_path"])
    assert progress["belts"]["white"]["stripes_earned"] == 1

    belt_page = client.get("/belt/white")
    assert belt_page.status_code == 200
    assert "stripe active" in belt_page.get_data(as_text=True)


def test_spaced_review_queue_populates_after_rep_becomes_overdue(tmp_path: Path, monkeypatch) -> None:
    env = _build_temp_dojo(tmp_path, monkeypatch)
    client = env["client"]

    result = client.post("/rep/white_001_01/evaluate", json={})
    assert result.status_code == 200
    assert result.get_json()["state"] == "PASS"

    progress = _load_progress(env["progress_path"])
    assert progress["reps"]["white_001_01"]["next_review"] is not None
    progress["reps"]["white_001_01"]["next_review"] = (
        datetime.now().replace(microsecond=0) - timedelta(minutes=5)
    ).isoformat()
    _save_progress(env["progress_path"], progress)

    queue = client.get("/review")
    html = queue.get_data(as_text=True)
    assert queue.status_code == 200
    assert "white_001_01" in html


def test_randori_circuit_flow_records_scores_and_finishes(tmp_path: Path, monkeypatch) -> None:
    env = _build_temp_dojo(tmp_path, monkeypatch)
    client = env["client"]
    progress = _load_progress(env["progress_path"])
    for rep_number in range(1, 4):
        progress["reps"][f"white_001_{rep_number:02d}"]["completed"] = True
    _save_progress(env["progress_path"], progress)

    started = client.post(
        "/randori/start",
        json={"belt": "white", "format": "circuit", "time_limit_seconds": 300},
    )
    payload = started.get_json()
    assert started.status_code == 200
    assert payload["ok"] is True
    sid = payload["session_id"]
    assert sid in dojo.RANDORI_SESSIONS

    session_page = client.get(f"/randori/{sid}")
    session_html = session_page.get_data(as_text=True)
    assert session_page.status_code == 200
    assert 'data-timer-seconds="300"' in session_html

    reps = list(dojo.RANDORI_SESSIONS[sid]["reps"])
    assert reps
    last_response = None
    for rep_id in reps:
        last_response = client.post(f"/randori/{sid}/score", json={"rep_id": rep_id, "stars": 3})
        assert last_response.status_code == 200
    assert last_response is not None
    assert last_response.get_json()["finished"] is True

    updated = _load_progress(env["progress_path"])
    for rep_id in reps:
        history = updated["reps"][rep_id]["randori_scores"]
        assert history
        assert history[-1]["stars"] == 3


def test_randori_graduation_logic_unlocks_next_belt_when_eligible(
    tmp_path: Path, monkeypatch
) -> None:
    env = _build_temp_dojo(tmp_path, monkeypatch)
    client = env["client"]
    progress = _load_progress(env["progress_path"])
    for kata_index in range(1, 11):
        kata_id = f"white_{kata_index:03d}"
        for rep_number in range(1, 11):
            progress["reps"][f"{kata_id}_{rep_number:02d}"]["completed"] = True
    progress["belts"]["white"]["stripes_earned"] = 4
    _save_progress(env["progress_path"], progress)

    dojo.RANDORI_SESSIONS["sid-grad-int"] = {
        "session_id": "sid-grad-int",
        "belt": "white",
        "belts": ["white"],
        "format": "cross_belt",
        "reps": ["white_001_10"],
        "current_index": 0,
        "scores": {},
        "time_limit_seconds": 600,
        "started_at": "2026-02-16T10:00:00",
        "finished": False,
        "graduation_passed": False,
    }

    done = client.post("/randori/sid-grad-int/score", json={"rep_id": "white_001_10", "stars": 4})
    payload = done.get_json()
    assert done.status_code == 200
    assert payload["graduation_passed"] is True

    final_progress = _load_progress(env["progress_path"])
    assert final_progress["belts"]["white"]["graduated"] is True
    assert final_progress["belts"]["yellow"]["status"] == "in_progress"


def test_self_assessment_rep10_updates_progress(tmp_path: Path, monkeypatch) -> None:
    env = _build_temp_dojo(tmp_path, monkeypatch)
    client = env["client"]

    rep_page = client.get("/rep/white_001_10")
    assert rep_page.status_code == 200
    assert "Self-Assess Pass" in rep_page.get_data(as_text=True)

    assessed = client.post("/rep/white_001_10/self-assess", json={"passed": True})
    payload = assessed.get_json()
    assert assessed.status_code == 200
    assert payload["ok"] is True
    assert payload["passed"] is True

    progress = _load_progress(env["progress_path"])
    rep10 = progress["reps"]["white_001_10"]
    assert rep10["completed"] is True
    assert rep10["pass"] == 1
    assert rep10["attempts"] == 1


def test_solution_access_control_blocks_then_allows_after_attempt(
    tmp_path: Path, monkeypatch
) -> None:
    env = _build_temp_dojo(tmp_path, monkeypatch)
    client = env["client"]

    blocked = client.get("/rep/white_001_06/solution")
    assert blocked.status_code == 403

    evaluated = client.post("/rep/white_001_06/evaluate", json={})
    assert evaluated.status_code == 200
    assert evaluated.get_json()["state"] == "PASS"

    opened = client.get("/rep/white_001_06/solution")
    assert opened.status_code == 200
    assert "white_001_06" in opened.get_data(as_text=True)


def test_init_idempotency_second_run_does_not_overwrite_progress(
    tmp_path: Path, monkeypatch, capsys
) -> None:
    workspace = tmp_path / "init_workspace"
    workspace.mkdir(parents=True, exist_ok=True)
    belt_dirs = {"white": "01_white_belt", "yellow": "02_yellow_belt"}
    manifest_path = workspace / "kata_manifest.json"
    progress_path = workspace / "progress.json"
    practice_log_path = workspace / "practice_log.md"
    solutions_dir = workspace / "solutions"
    retro_temp = workspace / "retro_temp"
    manifest_path.write_text(json.dumps(_white_kata_manifest(), indent=2), encoding="utf-8")

    monkeypatch.setattr(dojo, "PROJECT_ROOT", workspace)
    monkeypatch.setattr(dojo, "BELT_DIRS", belt_dirs)
    monkeypatch.setattr(dojo, "MANIFEST_PATH", manifest_path)
    monkeypatch.setattr(dojo, "PROGRESS_PATH", progress_path)
    monkeypatch.setattr(dojo, "PRACTICE_LOG_PATH", practice_log_path)
    monkeypatch.setattr(dojo, "SOLUTIONS_DIR", solutions_dir)
    monkeypatch.setattr(dojo, "RETRO_TEMP_DIR", retro_temp)
    monkeypatch.setattr(
        dojo,
        "scaffold_white_belt",
        lambda: {
            "created_reps": 0,
            "created_solutions": 0,
            "skipped_reps": 100,
            "skipped_solutions": 100,
        },
    )

    dojo.initialize_dojo()
    first = json.loads(progress_path.read_text(encoding="utf-8"))
    first_out = capsys.readouterr().out
    assert "Initialized dojo" in first_out

    dojo.initialize_dojo()
    second = json.loads(progress_path.read_text(encoding="utf-8"))
    second_out = capsys.readouterr().out
    assert "Already initialized" in second_out
    assert first == second


def test_open_in_vscode_route_opens_exact_file_and_status_codes(
    tmp_path: Path, monkeypatch
) -> None:
    env = _build_temp_dojo(tmp_path, monkeypatch)
    client = env["client"]
    rep_path, _ = env["paths"]["white_001_01"]

    opened_args: dict[str, list[str]] = {}

    def _fake_run(args, check=False):
        opened_args["args"] = args
        return subprocess.CompletedProcess(args=args, returncode=0)

    monkeypatch.setattr(dojo.subprocess, "run", _fake_run)

    bad = client.post("/open-in-vscode", json={})
    assert bad.status_code == 400

    missing = client.post("/open-in-vscode", json={"filepath": "missing_file.py"})
    assert missing.status_code == 404

    ok = client.post("/open-in-vscode", json={"filepath": str(rep_path)})
    assert ok.status_code == 200
    assert ok.get_json()["ok"] is True
    assert opened_args["args"] == ["code", str(rep_path.resolve())]


def test_error_pages_404_and_500_use_base_theme(tmp_path: Path, monkeypatch) -> None:
    env = _build_temp_dojo(tmp_path, monkeypatch)
    app = env["app"]

    @app.get("/boom")
    def boom():
        raise RuntimeError("forced")

    app.config["TESTING"] = False
    app.config["PROPAGATE_EXCEPTIONS"] = False
    client = app.test_client()

    not_found = client.get("/does-not-exist")
    nf_html = not_found.get_data(as_text=True)
    assert not_found.status_code == 404
    assert "CyberBushido Dojo" in nf_html

    internal = client.get("/boom")
    ie_html = internal.get_data(as_text=True)
    assert internal.status_code == 500
    assert "CyberBushido Dojo" in ie_html


def test_practice_log_markdown_and_progress_json_stay_valid_after_operations(
    tmp_path: Path, monkeypatch
) -> None:
    env = _build_temp_dojo(tmp_path, monkeypatch)
    client = env["client"]

    client.post("/rep/white_001_01/evaluate", json={})
    client.post("/kata/white_002/retro", json={"code": "print('retro pass')"})
    client.post(
        "/log/mark-done",
        json={
            "session_type": "Review",
            "belt": "white",
            "kata": "white_001",
            "rep": "white_001_01",
            "outcome": "PASS",
            "notes": "First note",
            "next_action": "Continue",
        },
    )
    client.post(
        "/log/mark-done",
        json={
            "session_type": "Randori",
            "belt": "white",
            "kata": "mixed",
            "rep": "white_001_01",
            "outcome": "3/5",
            "notes": "Second note",
            "next_action": "Review",
        },
    )

    progress = json.loads(env["progress_path"].read_text(encoding="utf-8"))
    assert "student" in progress and "reps" in progress and "kata" in progress

    log_text = env["practice_log"].read_text(encoding="utf-8")
    assert log_text.count("## ") == 2
    assert "- Session Type: Review" in log_text
    assert "- Session Type: Randori" in log_text
