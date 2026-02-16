import json
import subprocess
from datetime import datetime
from pathlib import Path
from typing import Any

from config import MANIFEST_PATH, PROGRESS_PATH, RETRO_TEMP_DIR
from evaluation import normalize_output


def _now_iso() -> str:
    return datetime.now().replace(microsecond=0).isoformat()


def _load_manifest() -> list[dict[str, Any]]:
    if not MANIFEST_PATH.exists():
        return []
    return json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))


def _load_progress() -> dict[str, Any]:
    if not PROGRESS_PATH.exists():
        raise FileNotFoundError(f"progress.json not found: {PROGRESS_PATH}")
    progress = json.loads(PROGRESS_PATH.read_text(encoding="utf-8"))
    progress.setdefault("student", {})
    progress.setdefault("kata", {})
    return progress


def _save_progress(progress: dict[str, Any]) -> None:
    PROGRESS_PATH.write_text(json.dumps(progress, indent=2), encoding="utf-8")


def _ensure_kata_progress(progress: dict[str, Any], kata_id: str, requires_retro: bool) -> dict[str, Any]:
    kata_state = progress["kata"].setdefault(
        kata_id,
        {
            "retro_passed": not requires_retro,
            "retro_attempts": 0,
            "current_rep": 0,
            "highest_pass": 0,
            "completed": False,
            "started_at": None,
            "completed_at": None,
        },
    )
    kata_state.setdefault("retro_passed", not requires_retro)
    kata_state.setdefault("retro_attempts", 0)
    return kata_state


def evaluate_retro(kata_id: str, student_code: str) -> dict[str, Any]:
    manifest = _load_manifest()
    kata = next((item for item in manifest if item["id"] == kata_id), None)
    if not kata:
        return {"passed": False, "message": "Kata not found."}

    progress = _load_progress()
    progress["student"]["last_session"] = _now_iso()

    expected = kata.get("retro_expected_output")
    requires_retro = kata.get("recall_kata_id") is not None
    kata_progress = _ensure_kata_progress(progress, kata_id, requires_retro=requires_retro)

    if expected is None:
        kata_progress["retro_passed"] = True
        _save_progress(progress)
        return {"passed": True, "message": "No RETRO gate required for this kata."}

    kata_progress["retro_attempts"] = int(kata_progress.get("retro_attempts", 0)) + 1

    RETRO_TEMP_DIR.mkdir(parents=True, exist_ok=True)
    temp_path = RETRO_TEMP_DIR / f"{kata_id}_retro.py"
    temp_path.write_text(student_code, encoding="utf-8")

    passed = False
    try:
        run = subprocess.run(
            ["python", str(temp_path)],
            capture_output=True,
            text=True,
            timeout=10,
        )
        passed = run.returncode == 0 and normalize_output(run.stdout) == normalize_output(str(expected))
    except subprocess.TimeoutExpired:
        passed = False
    finally:
        temp_path.unlink(missing_ok=True)

    if passed:
        kata_progress["retro_passed"] = True

    _save_progress(progress)
    if passed:
        return {"passed": True, "message": "RETRO passed. Kata unlocked."}
    return {"passed": False, "message": "Memory incomplete. Try again."}
