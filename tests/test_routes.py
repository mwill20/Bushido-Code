import json
from datetime import datetime, timedelta
from pathlib import Path

import dojo
import progress_engine as pe


def _manifest() -> list[dict]:
    use_cases = [
        "port_scan_iteration",
        "blocklist_iteration",
        "firewall_log_parsing",
        "dns_lookups",
        "packet_header_inspection",
        "open_port_enumeration",
        "network_interface_listing",
        "arp_table_traversal",
        "http_response_parsing",
        "routing_table_analysis",
    ]
    common = {
        "governing_principle": "Shoshin",
        "difficulty": "Easy",
        "rep_count": 10,
        "scroll_quote": "Discipline through repetition.",
        "concept_explanation": "Concept panel.",
        "security_context": "Context panel.",
        "code_breakdown": "Breakdown panel.",
        "stub_template": "print(____)",
        "recall_concept": None,
        "retro_prompt": None,
        "retro_expected_output": None,
    }
    return [
        {
            **common,
            "id": "white_001",
            "belt": "white",
            "order": 1,
            "title": "For Loops",
            "concept_title": "For Loops",
            "use_cases": use_cases,
            "recall_kata_id": None,
        },
        {
            **common,
            "id": "yellow_001",
            "belt": "yellow",
            "order": 1,
            "title": "Functions",
            "concept_title": "Functions",
            "use_cases": [f"use_case_{idx:02d}" for idx in range(1, 11)],
            "recall_kata_id": "white_010",
        },
    ]


def _setup_env(tmp_path: Path, monkeypatch):
    manifest = _manifest()
    manifest_path = tmp_path / "kata_manifest.json"
    progress_path = tmp_path / "progress.json"
    practice_log_path = tmp_path / "practice_log.md"
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    practice_log_path.write_text("", encoding="utf-8")

    progress = dojo.build_initial_progress()
    progress, _ = dojo._ensure_progress_shape(progress, manifest)
    progress_path.write_text(json.dumps(progress, indent=2), encoding="utf-8")

    monkeypatch.setattr(dojo, "MANIFEST_PATH", manifest_path)
    monkeypatch.setattr(dojo, "PROGRESS_PATH", progress_path)
    monkeypatch.setattr(dojo, "PRACTICE_LOG_PATH", practice_log_path)
    monkeypatch.setattr(pe, "MANIFEST_PATH", manifest_path)
    monkeypatch.setattr(pe, "PROGRESS_PATH", progress_path)
    dojo.RANDORI_SESSIONS.clear()
    return manifest_path, progress_path, practice_log_path


def _load_progress(progress_path: Path) -> dict:
    return json.loads(progress_path.read_text(encoding="utf-8"))


def _save_progress(progress_path: Path, progress: dict) -> None:
    progress_path.write_text(json.dumps(progress, indent=2), encoding="utf-8")


def test_review_queue_shows_only_overdue_and_rep_actions(tmp_path: Path, monkeypatch) -> None:
    _, progress_path, _ = _setup_env(tmp_path, monkeypatch)
    progress = _load_progress(progress_path)
    now = datetime.now().replace(microsecond=0)
    progress["reps"]["white_001_01"]["next_review"] = (now - timedelta(days=1)).isoformat()
    progress["reps"]["white_001_02"]["next_review"] = (now + timedelta(days=1)).isoformat()
    _save_progress(progress_path, progress)

    app = dojo.create_app()
    app.config["TESTING"] = True
    client = app.test_client()

    review = client.get("/review")
    html = review.get_data(as_text=True)
    assert review.status_code == 200
    assert "white_001_01" in html
    assert "white_001_02" not in html
    assert 'href="/rep/white_001_01"' in html
    assert "Open in VS Code" in html

    rep = client.get("/rep/white_001_01")
    rep_html = rep.get_data(as_text=True)
    assert rep.status_code == 200
    assert "Open in VS Code" in rep_html
    assert "Evaluate" in rep_html


def test_randori_start_creates_session_with_random_completed_reps(
    tmp_path: Path, monkeypatch
) -> None:
    _, progress_path, _ = _setup_env(tmp_path, monkeypatch)
    progress = _load_progress(progress_path)
    for rep_num in range(1, 5):
        progress["reps"][f"white_001_{rep_num:02d}"]["completed"] = True
    _save_progress(progress_path, progress)

    app = dojo.create_app()
    app.config["TESTING"] = True
    client = app.test_client()

    response = client.post(
        "/randori/start",
        json={"belt": "white", "format": "circuit", "time_limit_seconds": 300},
    )
    assert response.status_code == 200
    payload = response.get_json()
    assert payload["ok"] is True
    session_id = payload["session_id"]
    assert session_id in dojo.RANDORI_SESSIONS

    session = dojo.RANDORI_SESSIONS[session_id]
    assert session["time_limit_seconds"] == 300
    assert 1 <= len(session["reps"]) <= 3
    assert all(rep_id.startswith("white_001_") for rep_id in session["reps"])

    session_page = client.get(f"/randori/{session_id}")
    html = session_page.get_data(as_text=True)
    assert 'data-timer-seconds="300"' in html
    assert 'id="randori-timer"' in html


def test_randori_score_records_per_rep_stars_in_progress(tmp_path: Path, monkeypatch) -> None:
    _, progress_path, _ = _setup_env(tmp_path, monkeypatch)
    progress = _load_progress(progress_path)
    progress["reps"]["white_001_01"]["completed"] = True
    _save_progress(progress_path, progress)

    dojo.RANDORI_SESSIONS["sid-score"] = {
        "session_id": "sid-score",
        "belt": "white",
        "belts": ["white"],
        "format": "single",
        "reps": ["white_001_01"],
        "current_index": 0,
        "scores": {},
        "time_limit_seconds": 120,
        "started_at": "2026-02-16T10:00:00",
        "finished": False,
        "graduation_passed": False,
    }

    app = dojo.create_app()
    app.config["TESTING"] = True
    client = app.test_client()
    response = client.post("/randori/sid-score/score", json={"rep_id": "white_001_01", "stars": 5})
    assert response.status_code == 200
    payload = response.get_json()
    assert payload["ok"] is True

    updated = _load_progress(progress_path)
    scores = updated["reps"]["white_001_01"]["randori_scores"]
    assert scores
    assert scores[-1]["stars"] == 5


def test_graduation_randori_unlocks_next_belt_when_score_is_four_plus(
    tmp_path: Path, monkeypatch
) -> None:
    _, progress_path, _ = _setup_env(tmp_path, monkeypatch)
    progress = _load_progress(progress_path)
    for rep_num in range(1, 11):
        rep_id = f"white_001_{rep_num:02d}"
        progress["reps"][rep_id]["completed"] = True
    _save_progress(progress_path, progress)

    dojo.RANDORI_SESSIONS["sid-grad"] = {
        "session_id": "sid-grad",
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

    app = dojo.create_app()
    app.config["TESTING"] = True
    client = app.test_client()

    response = client.post("/randori/sid-grad/score", json={"rep_id": "white_001_10", "stars": 4})
    assert response.status_code == 200
    payload = response.get_json()
    assert payload["graduation_passed"] is True

    updated = _load_progress(progress_path)
    assert updated["belts"]["white"]["graduated"] is True
    assert updated["belts"]["white"]["status"] == "completed"
    assert updated["belts"]["yellow"]["status"] == "in_progress"


def test_practice_log_displays_chronological_entries(tmp_path: Path, monkeypatch) -> None:
    _, _, practice_log_path = _setup_env(tmp_path, monkeypatch)
    practice_log_path.write_text(
        "\n".join(
            [
                "## 2026-02-16T08:00:00",
                "- Session Type: Weekday",
                "- Belt: white",
                "- Kata: white_001",
                "- Rep: white_001_01",
                "- Outcome: PASS",
                "- Notes: First entry",
                "- Next Action: Continue",
                "",
                "## 2026-02-16T09:00:00",
                "- Session Type: Randori",
                "- Belt: white",
                "- Kata: mixed",
                "- Rep: white_001_09",
                "- Outcome: 4/5",
                "- Notes: Second entry",
                "- Next Action: Review",
                "",
            ]
        ),
        encoding="utf-8",
    )

    app = dojo.create_app()
    app.config["TESTING"] = True
    client = app.test_client()
    response = client.get("/log")
    html = response.get_data(as_text=True)
    assert response.status_code == 200
    assert "2026-02-16T08:00:00" in html
    assert "2026-02-16T09:00:00" in html
    assert html.find("2026-02-16T08:00:00") < html.find("2026-02-16T09:00:00")


def test_mark_done_appends_practice_log_with_timestamp_and_session_data(
    tmp_path: Path, monkeypatch
) -> None:
    _, progress_path, practice_log_path = _setup_env(tmp_path, monkeypatch)
    progress = _load_progress(progress_path)
    progress["reps"]["white_001_01"]["completed"] = True
    _save_progress(progress_path, progress)

    app = dojo.create_app()
    app.config["TESTING"] = True
    client = app.test_client()

    payload = {
        "session_type": "Review",
        "belt": "white",
        "kata": "white_001",
        "rep": "white_001_01",
        "outcome": "PASS",
        "notes": "Solid run",
        "next_action": "Move to rep 02",
    }
    response = client.post("/log/mark-done", json=payload)
    assert response.status_code == 200
    data = response.get_json()
    assert data["ok"] is True
    assert "timestamp" in data

    log_text = practice_log_path.read_text(encoding="utf-8")
    assert f"## {data['timestamp']}" in log_text
    assert "- Session Type: Review" in log_text
    assert "- Belt: white" in log_text
    assert "- Kata: white_001" in log_text
    assert "- Rep: white_001_01" in log_text
    assert "- Outcome: PASS" in log_text
