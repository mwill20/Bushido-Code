import json
from datetime import datetime, timedelta
from pathlib import Path

import progress_engine as pe


def _manifest() -> list[dict]:
    return [
        {"id": "white_001", "belt": "white", "rep_count": 10},
        {"id": "white_002", "belt": "white", "rep_count": 10},
        {"id": "yellow_001", "belt": "yellow", "rep_count": 10},
    ]


def _fresh_progress(manifest: list[dict]) -> dict:
    now = "2026-02-15T10:00:00"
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
            },
            "yellow": {
                "status": "locked",
                "stripes_earned": 0,
                "graduated": False,
                "graduation_randori_score": None,
                "unlocked_at": None,
                "graduated_at": None,
            },
        },
        "kata": {},
        "reps": {},
    }

    for kata in manifest:
        progress["kata"][kata["id"]] = {
            "retro_passed": True,
            "retro_attempts": 0,
            "current_rep": 0,
            "highest_pass": 0,
            "completed": False,
            "started_at": None,
            "completed_at": None,
        }
        for rep_num in range(1, kata["rep_count"] + 1):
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


def _setup_env(tmp_path: Path, monkeypatch):
    manifest_path = tmp_path / "kata_manifest.json"
    progress_path = tmp_path / "progress.json"
    manifest = _manifest()
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    progress_path.write_text(json.dumps(_fresh_progress(manifest), indent=2), encoding="utf-8")

    monkeypatch.setattr(pe, "MANIFEST_PATH", manifest_path)
    monkeypatch.setattr(pe, "PROGRESS_PATH", progress_path)
    return manifest_path, progress_path


def test_record_pass_updates_streak_timestamps_and_completion(tmp_path: Path, monkeypatch) -> None:
    _setup_env(tmp_path, monkeypatch)
    fixed_now = datetime(2026, 2, 16, 9, 0, 0)
    monkeypatch.setattr(pe, "_now", lambda: fixed_now)

    progress = pe.load_progress()
    progress["student"]["streak"] = 2
    progress["student"]["best_streak"] = 2
    pe.save_progress(progress)

    updated = pe.record_pass("white_001_01")
    rep = updated["reps"]["white_001_01"]
    assert rep["completed"] is True
    assert rep["attempts"] == 1
    assert rep["pass"] == 1
    assert rep["first_completed"] == "2026-02-16T09:00:00"
    assert rep["last_completed"] == "2026-02-16T09:00:00"
    assert updated["student"]["streak"] == 3
    assert updated["student"]["best_streak"] == 3
    assert updated["kata"]["white_001"]["current_rep"] == 1
    assert updated["kata"]["white_001"]["highest_pass"] == 1


def test_record_fail_resets_streak_and_keeps_completed_status(tmp_path: Path, monkeypatch) -> None:
    _setup_env(tmp_path, monkeypatch)
    progress = pe.load_progress()
    progress["student"]["streak"] = 5
    progress["reps"]["white_001_01"]["completed"] = True
    progress["reps"]["white_001_01"]["attempts"] = 2
    progress["reps"]["white_001_01"]["clean_streak"] = 2
    pe.save_progress(progress)

    updated = pe.record_fail("white_001_01")
    rep = updated["reps"]["white_001_01"]
    assert updated["student"]["streak"] == 0
    assert rep["completed"] is True
    assert rep["attempts"] == 3
    assert rep["clean_streak"] == 0


def test_calculate_stripes_counts_0_to_4_by_tiers(tmp_path: Path, monkeypatch) -> None:
    _setup_env(tmp_path, monkeypatch)
    progress = pe.load_progress()
    assert pe.calculate_stripes("white") == 0

    for kata_id in ("white_001", "white_002"):
        for rep in range(1, 4):
            progress["reps"][f"{kata_id}_{rep:02d}"]["completed"] = True
    pe.save_progress(progress)
    assert pe.calculate_stripes("white") == 1

    for kata_id in ("white_001", "white_002"):
        for rep in range(4, 6):
            progress["reps"][f"{kata_id}_{rep:02d}"]["completed"] = True
    pe.save_progress(progress)
    assert pe.calculate_stripes("white") == 2

    for kata_id in ("white_001", "white_002"):
        for rep in range(6, 8):
            progress["reps"][f"{kata_id}_{rep:02d}"]["completed"] = True
    pe.save_progress(progress)
    assert pe.calculate_stripes("white") == 3

    for kata_id in ("white_001", "white_002"):
        for rep in range(8, 10):
            progress["reps"][f"{kata_id}_{rep:02d}"]["completed"] = True
    pe.save_progress(progress)
    assert pe.calculate_stripes("white") == 4


def test_schedule_review_sets_expected_future_timestamps(tmp_path: Path, monkeypatch) -> None:
    _setup_env(tmp_path, monkeypatch)
    fixed_now = datetime(2026, 2, 16, 10, 30, 0)
    monkeypatch.setattr(pe, "_now", lambda: fixed_now)

    pe.schedule_review("white_001_01", 1)
    due_1 = datetime.fromisoformat(pe.load_progress()["reps"]["white_001_01"]["next_review"])
    assert due_1 == fixed_now + timedelta(days=1)

    pe.schedule_review("white_001_01", 2)
    due_2 = datetime.fromisoformat(pe.load_progress()["reps"]["white_001_01"]["next_review"])
    assert due_2 == fixed_now + timedelta(days=3)

    pe.schedule_review("white_001_01", 3)
    due_3 = datetime.fromisoformat(pe.load_progress()["reps"]["white_001_01"]["next_review"])
    assert due_3 == fixed_now + timedelta(days=7)

    pe.schedule_review("white_001_01", 4)
    due_4 = datetime.fromisoformat(pe.load_progress()["reps"]["white_001_01"]["next_review"])
    assert due_4 == fixed_now + timedelta(days=14)


def test_get_review_queue_returns_overdue_sorted(tmp_path: Path, monkeypatch) -> None:
    _setup_env(tmp_path, monkeypatch)
    now = datetime(2026, 2, 16, 12, 0, 0)
    monkeypatch.setattr(pe, "_now", lambda: now)

    progress = pe.load_progress()
    progress["reps"]["white_001_01"]["next_review"] = (now - timedelta(days=2)).isoformat()
    progress["reps"]["white_001_02"]["next_review"] = (now - timedelta(hours=1)).isoformat()
    progress["reps"]["white_001_03"]["next_review"] = (now + timedelta(days=1)).isoformat()
    pe.save_progress(progress)

    queue = pe.get_review_queue()
    assert [item["rep_id"] for item in queue] == ["white_001_01", "white_001_02"]


def test_check_graduation_false_when_any_criteria_missing(tmp_path: Path, monkeypatch) -> None:
    _setup_env(tmp_path, monkeypatch)
    progress = pe.load_progress()

    for kata_id in ("white_001", "white_002"):
        for rep in range(1, 10):
            progress["reps"][f"{kata_id}_{rep:02d}"]["completed"] = True
    progress["belts"]["white"]["graduation_randori_score"] = 5
    pe.save_progress(progress)
    assert pe.check_graduation("white") is False

    for kata_id in ("white_001", "white_002"):
        progress["reps"][f"{kata_id}_10"]["completed"] = True
    progress["belts"]["white"]["graduation_randori_score"] = 3
    pe.save_progress(progress)
    assert pe.check_graduation("white") is False


def test_check_graduation_true_when_all_criteria_met(tmp_path: Path, monkeypatch) -> None:
    _setup_env(tmp_path, monkeypatch)
    progress = pe.load_progress()
    for kata_id in ("white_001", "white_002"):
        for rep in range(1, 11):
            progress["reps"][f"{kata_id}_{rep:02d}"]["completed"] = True
    progress["belts"]["white"]["graduation_randori_score"] = 4
    pe.save_progress(progress)

    assert pe.check_graduation("white") is True


def test_save_progress_atomic_write_and_valid_json(tmp_path: Path, monkeypatch) -> None:
    _setup_env(tmp_path, monkeypatch)
    progress = pe.load_progress()
    progress["student"]["streak"] = 9
    pe.save_progress(progress)

    loaded = json.loads((tmp_path / "progress.json").read_text(encoding="utf-8"))
    assert loaded["student"]["streak"] == 9
    assert not (tmp_path / "progress.json.tmp").exists()
