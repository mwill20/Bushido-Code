import json
import os
import re
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any

from config import MANIFEST_PATH, PROGRESS_PATH


def _now() -> datetime:
    return datetime.now()


def _now_iso() -> str:
    return _now().replace(microsecond=0).isoformat()


def _parse_iso(value: str | None) -> datetime | None:
    if not value:
        return None
    try:
        return datetime.fromisoformat(value)
    except ValueError:
        return None


def _load_manifest() -> list[dict[str, Any]]:
    if not MANIFEST_PATH.exists():
        return []
    return json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))


def _manifest_for_belt(belt_name: str) -> list[dict[str, Any]]:
    manifest = _load_manifest()
    return [kata for kata in manifest if kata.get("belt") == belt_name]


def _rep_id_parts(rep_id: str) -> tuple[str, int]:
    match = re.fullmatch(r"([a-z]+_\d{3})_(\d{2})", rep_id)
    if not match:
        raise ValueError(f"Invalid rep_id format: {rep_id}")
    return match.group(1), int(match.group(2))


def _belt_from_kata_id(kata_id: str) -> str:
    return kata_id.split("_", 1)[0]


def _kata_completed(progress: dict[str, Any], kata: dict[str, Any]) -> bool:
    kata_id = kata["id"]
    rep_count = int(kata["rep_count"])
    for rep_number in range(1, rep_count + 1):
        rep_id = f"{kata_id}_{rep_number:02d}"
        rep_state = progress["reps"].get(rep_id, {})
        if not bool(rep_state.get("completed", False)):
            return False
    return True


def _recompute_totals(progress: dict[str, Any], manifest: list[dict[str, Any]]) -> None:
    progress["student"]["total_reps_completed"] = sum(
        1 for state in progress["reps"].values() if bool(state.get("completed", False))
    )
    progress["student"]["total_kata_completed"] = sum(
        1 for kata in manifest if _kata_completed(progress, kata)
    )


def _ensure_progress_shape(progress: dict[str, Any]) -> dict[str, Any]:
    progress.setdefault("student", {})
    progress.setdefault("belts", {})
    progress.setdefault("kata", {})
    progress.setdefault("reps", {})
    return progress


def _calculate_stripes_from_progress(
    progress: dict[str, Any], belt_manifest: list[dict[str, Any]]
) -> int:
    if not belt_manifest:
        return 0

    stripes = 0
    stripe_tiers = [(1, 3), (4, 5), (6, 7), (8, 9)]
    for start, end in stripe_tiers:
        earned = True
        for kata in belt_manifest:
            kata_id = kata["id"]
            for rep_number in range(start, end + 1):
                rep_id = f"{kata_id}_{rep_number:02d}"
                rep_state = progress["reps"].get(rep_id, {})
                if not bool(rep_state.get("completed", False)):
                    earned = False
                    break
            if not earned:
                break
        if earned:
            stripes += 1
        else:
            break
    return stripes


def load_progress() -> dict[str, Any]:
    if not PROGRESS_PATH.exists():
        raise FileNotFoundError(f"progress.json not found: {PROGRESS_PATH}")
    data = json.loads(PROGRESS_PATH.read_text(encoding="utf-8"))
    return _ensure_progress_shape(data)


def save_progress(data: dict[str, Any]) -> None:
    progress = _ensure_progress_shape(data)
    PROGRESS_PATH.parent.mkdir(parents=True, exist_ok=True)

    temp_path = PROGRESS_PATH.with_suffix(PROGRESS_PATH.suffix + ".tmp")
    payload = json.dumps(progress, indent=2)
    with open(temp_path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(payload)

    os.replace(temp_path, PROGRESS_PATH)


def schedule_review(rep_id: str, pass_tier: int) -> None:
    progress = load_progress()

    if rep_id not in progress["reps"]:
        raise KeyError(f"Unknown rep id: {rep_id}")

    if pass_tier <= 1:
        delta_days = 1
    elif pass_tier == 2:
        delta_days = 3
    elif pass_tier == 3:
        delta_days = 7
    else:
        delta_days = 14

    due = (_now() + timedelta(days=delta_days)).replace(microsecond=0).isoformat()
    progress["reps"][rep_id]["next_review"] = due
    save_progress(progress)


def calculate_stripes(belt_name: str) -> int:
    manifest = _manifest_for_belt(belt_name)
    progress = load_progress()
    return _calculate_stripes_from_progress(progress, manifest)


def check_graduation(belt_name: str) -> bool:
    progress = load_progress()
    belt_manifest = _manifest_for_belt(belt_name)
    stripes = _calculate_stripes_from_progress(progress, belt_manifest)
    if stripes < 4:
        return False

    if not belt_manifest:
        return False

    for kata in belt_manifest:
        rep10_id = f"{kata['id']}_10"
        rep_state = progress["reps"].get(rep10_id, {})
        if not bool(rep_state.get("completed", False)):
            return False

    score = progress.get("belts", {}).get(belt_name, {}).get("graduation_randori_score")
    return isinstance(score, int) and score >= 4


def get_review_queue() -> list[dict[str, Any]]:
    progress = load_progress()
    now = _now()
    queue: list[tuple[datetime, str, dict[str, Any]]] = []

    for rep_id, rep_state in progress["reps"].items():
        due_at = _parse_iso(rep_state.get("next_review"))
        if due_at and due_at <= now:
            queue.append((due_at, rep_id, rep_state))

    queue.sort(key=lambda item: item[0])
    return [
        {
            "rep_id": rep_id,
            "next_review": due_at.replace(microsecond=0).isoformat(),
            "completed": bool(rep_state.get("completed", False)),
            "pass": int(rep_state.get("pass", 0)),
            "attempts": int(rep_state.get("attempts", 0)),
        }
        for due_at, rep_id, rep_state in queue
    ]


def record_pass(rep_id: str) -> dict[str, Any]:
    progress = load_progress()
    manifest = _load_manifest()

    if rep_id not in progress["reps"]:
        raise KeyError(f"Unknown rep id: {rep_id}")

    kata_id, rep_number = _rep_id_parts(rep_id)
    belt_name = _belt_from_kata_id(kata_id)
    now_iso = _now_iso()

    rep_state = progress["reps"][rep_id]
    rep_state["attempts"] = int(rep_state.get("attempts", 0)) + 1
    rep_state["completed"] = True
    rep_state["pass"] = min(3, int(rep_state.get("pass", 0)) + 1)
    rep_state["clean_streak"] = int(rep_state.get("clean_streak", 0)) + 1
    if not rep_state.get("first_completed"):
        rep_state["first_completed"] = now_iso
    rep_state["last_completed"] = now_iso

    if rep_state["pass"] <= 1:
        delta_days = 1
    elif rep_state["pass"] == 2:
        delta_days = 3
    else:
        delta_days = 7
    rep_state["next_review"] = (_now() + timedelta(days=delta_days)).replace(
        microsecond=0
    ).isoformat()

    student = progress["student"]
    student["streak"] = int(student.get("streak", 0)) + 1
    student["best_streak"] = max(int(student.get("best_streak", 0)), int(student["streak"]))
    student["last_session"] = now_iso

    kata_state = progress["kata"].setdefault(
        kata_id,
        {
            "retro_passed": True,
            "retro_attempts": 0,
            "current_rep": 0,
            "highest_pass": 0,
            "completed": False,
            "started_at": None,
            "completed_at": None,
        },
    )
    kata_state["current_rep"] = max(int(kata_state.get("current_rep", 0)), rep_number)
    kata_state["highest_pass"] = max(int(kata_state.get("highest_pass", 0)), int(rep_state["pass"]))
    if not kata_state.get("started_at"):
        kata_state["started_at"] = now_iso

    kata_manifest = next((item for item in manifest if item["id"] == kata_id), None)
    if kata_manifest and _kata_completed(progress, kata_manifest):
        if not bool(kata_state.get("completed", False)):
            kata_state["completed"] = True
            kata_state["completed_at"] = now_iso

    stripes = calculate_stripes(belt_name)
    if belt_name in progress.get("belts", {}):
        progress["belts"][belt_name]["stripes_earned"] = stripes

    _recompute_totals(progress, manifest)
    save_progress(progress)
    return progress


def record_fail(rep_id: str) -> dict[str, Any]:
    progress = load_progress()

    if rep_id not in progress["reps"]:
        raise KeyError(f"Unknown rep id: {rep_id}")

    kata_id, rep_number = _rep_id_parts(rep_id)
    now_iso = _now_iso()

    rep_state = progress["reps"][rep_id]
    rep_state["attempts"] = int(rep_state.get("attempts", 0)) + 1
    rep_state["clean_streak"] = 0

    student = progress["student"]
    student["streak"] = 0
    student["last_session"] = now_iso

    kata_state = progress["kata"].setdefault(
        kata_id,
        {
            "retro_passed": True,
            "retro_attempts": 0,
            "current_rep": 0,
            "highest_pass": 0,
            "completed": False,
            "started_at": None,
            "completed_at": None,
        },
    )
    kata_state["current_rep"] = max(int(kata_state.get("current_rep", 0)), rep_number)
    if not kata_state.get("started_at"):
        kata_state["started_at"] = now_iso

    save_progress(progress)
    return progress
