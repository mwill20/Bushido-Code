import argparse
import json
import random
import re
import subprocess
import threading
import uuid
import webbrowser
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any

from flask import Flask, abort, jsonify, redirect, render_template, request, url_for

from config import (
    BELT_DIRS,
    MANIFEST_PATH,
    PRACTICE_LOG_PATH,
    PROGRESS_PATH,
    PROJECT_ROOT,
    RETRO_TEMP_DIR,
    SOLUTIONS_DIR,
    STATIC_DIR,
    TEMPLATES_DIR,
)
from evaluation import evaluate_rep as run_evaluation
from progress_engine import check_graduation as check_belt_graduation
from progress_engine import get_review_queue as load_review_queue
from retro_engine import evaluate_retro as run_retro_evaluation
from scaffold_engine import scaffold_white_belt

BELT_QUOTES = {
    "white": "Begin with discipline. End with discipline.",
    "yellow": "Perseverance turns repetition into strength.",
    "green": "Improve one detail at a time.",
    "blue": "Follow the form until the form follows you.",
    "purple": "Break patterns only after you master them.",
    "brown": "Flow appears after sustained pressure.",
    "red": "Hold composure when complexity rises.",
    "black": "Stay aware after every successful strike.",
    "gold": "Build what matters with deliberate craft.",
}

GOVERNING_PRINCIPLES = {
    "white": "Shoshin",
    "yellow": "Nintai",
    "green": "Kaizen",
    "blue": "Shu",
    "purple": "Ha",
    "brown": "Mushin",
    "red": "Fudoshin",
    "black": "Zanshin",
    "gold": "Ikigai",
}

RANDORI_SESSIONS: dict[str, dict[str, Any]] = {}


def _now_iso() -> str:
    return datetime.now().replace(microsecond=0).isoformat()


def _slugify(value: str) -> str:
    text = value.lower()
    text = re.sub(r"[^a-z0-9]+", "_", text)
    return re.sub(r"_+", "_", text).strip("_")


def _parse_iso(value: str | None) -> datetime | None:
    if not value:
        return None
    try:
        return datetime.fromisoformat(value)
    except ValueError:
        return None


def _next_belt_name(belt_name: str) -> str | None:
    ordered = list(BELT_DIRS.keys())
    if belt_name not in ordered:
        return None
    index = ordered.index(belt_name)
    if index + 1 >= len(ordered):
        return None
    return ordered[index + 1]


def _append_practice_log_entry(entry: dict[str, str]) -> None:
    timestamp = entry.get("timestamp", _now_iso())
    session_type = str(entry.get("session_type", "Practice")).strip() or "Practice"
    belt = str(entry.get("belt", "")).strip()
    kata = str(entry.get("kata", "")).strip()
    rep = str(entry.get("rep", "")).strip()
    outcome = str(entry.get("outcome", "")).strip()
    notes = str(entry.get("notes", "")).strip()
    next_action = str(entry.get("next_action", "")).strip()

    block = "\n".join(
        [
            f"## {timestamp}",
            f"- Session Type: {session_type}",
            f"- Belt: {belt}",
            f"- Kata: {kata}",
            f"- Rep: {rep}",
            f"- Outcome: {outcome}",
            f"- Notes: {notes}",
            f"- Next Action: {next_action}",
            "",
        ]
    )

    existing = ""
    if PRACTICE_LOG_PATH.exists():
        existing = PRACTICE_LOG_PATH.read_text(encoding="utf-8")

    prefix = ""
    if existing and not existing.endswith("\n\n"):
        prefix = "\n"
    with PRACTICE_LOG_PATH.open("a", encoding="utf-8", newline="\n") as handle:
        handle.write(prefix + block)


def _load_practice_log_entries() -> list[dict[str, str]]:
    if not PRACTICE_LOG_PATH.exists():
        return []
    text = PRACTICE_LOG_PATH.read_text(encoding="utf-8")
    lines = text.splitlines()
    entries: list[dict[str, str]] = []
    current: dict[str, str] | None = None

    key_map = {
        "session type": "session_type",
        "belt": "belt",
        "kata": "kata",
        "rep": "rep",
        "outcome": "outcome",
        "notes": "notes",
        "next action": "next_action",
    }

    for raw in lines:
        line = raw.strip()
        if line.startswith("## "):
            if current:
                entries.append(current)
            current = {
                "timestamp": line[3:].strip(),
                "session_type": "",
                "belt": "",
                "kata": "",
                "rep": "",
                "outcome": "",
                "notes": "",
                "next_action": "",
            }
            continue
        if not current or not line.startswith("- "):
            continue
        if ":" not in line:
            continue
        key, value = line[2:].split(":", 1)
        mapped = key_map.get(key.strip().lower())
        if mapped:
            current[mapped] = value.strip()

    if current:
        entries.append(current)
    return entries


def _kata_folder_name(kata: dict[str, Any]) -> str:
    return f"kata_{kata['order']:03d}_{_slugify(kata['title'])}"


def _rep_file_name(rep_number: int, use_case: str) -> str:
    return f"rep_{rep_number:02d}_{_slugify(use_case)}.py"


def _solution_file_name(rep_number: int, use_case: str) -> str:
    return f"rep_{rep_number:02d}_{_slugify(use_case)}_solution.py"


def _ensure_directory_layout() -> None:
    directories = [
        TEMPLATES_DIR,
        STATIC_DIR,
        STATIC_DIR / "css",
        STATIC_DIR / "js",
        PROJECT_ROOT / "tests",
        RETRO_TEMP_DIR,
        SOLUTIONS_DIR,
    ]

    for belt_dir in BELT_DIRS.values():
        directories.append(PROJECT_ROOT / belt_dir)
        directories.append(SOLUTIONS_DIR / belt_dir)

    for path in directories:
        path.mkdir(parents=True, exist_ok=True)


def build_initial_progress() -> dict[str, Any]:
    now = _now_iso()
    belts: dict[str, Any] = {}
    for belt_name in BELT_DIRS:
        unlocked = belt_name == "white"
        belts[belt_name] = {
            "status": "in_progress" if unlocked else "locked",
            "stripes_earned": 0,
            "graduated": False,
            "graduation_randori_score": None,
            "unlocked_at": now if unlocked else None,
            "graduated_at": None,
        }

    return {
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
        "belts": belts,
        "kata": {},
        "reps": {},
    }


def _load_manifest() -> list[dict[str, Any]]:
    if not MANIFEST_PATH.exists():
        return []
    return json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))


def _save_progress(progress: dict[str, Any]) -> None:
    PROGRESS_PATH.write_text(json.dumps(progress, indent=2), encoding="utf-8")

def _ensure_progress_shape(
    progress: dict[str, Any], manifest: list[dict[str, Any]]
) -> tuple[dict[str, Any], bool]:
    changed = False
    now = _now_iso()

    progress.setdefault("student", {})
    progress.setdefault("belts", {})
    progress.setdefault("kata", {})
    progress.setdefault("reps", {})

    student_defaults = {
        "current_belt": "white",
        "current_kata": manifest[0]["id"] if manifest else "white_001",
        "total_reps_completed": 0,
        "total_kata_completed": 0,
        "streak": 0,
        "best_streak": 0,
        "last_session": now,
        "dojo_started": now,
    }
    for key, default in student_defaults.items():
        if key not in progress["student"]:
            progress["student"][key] = default
            changed = True

    for belt_name in BELT_DIRS:
        if belt_name not in progress["belts"]:
            unlocked = belt_name == "white"
            progress["belts"][belt_name] = {
                "status": "in_progress" if unlocked else "locked",
                "stripes_earned": 0,
                "graduated": False,
                "graduation_randori_score": None,
                "unlocked_at": now if unlocked else None,
                "graduated_at": None,
            }
            changed = True

    for kata in manifest:
        kata_id = kata["id"]
        requires_retro = kata.get("recall_kata_id") is not None
        default_kata_progress = {
            "retro_passed": not requires_retro,
            "retro_attempts": 0,
            "current_rep": 0,
            "highest_pass": 0,
            "completed": False,
            "started_at": None,
            "completed_at": None,
        }
        if kata_id not in progress["kata"]:
            progress["kata"][kata_id] = default_kata_progress
            changed = True
        else:
            for key, default in default_kata_progress.items():
                if key not in progress["kata"][kata_id]:
                    progress["kata"][kata_id][key] = default
                    changed = True

        for rep_number in range(1, int(kata["rep_count"]) + 1):
            rep_id = f"{kata_id}_{rep_number:02d}"
            default_rep_progress = {
                "completed": False,
                "pass": 0,
                "attempts": 0,
                "first_completed": None,
                "last_completed": None,
                "next_review": None,
                "clean_streak": 0,
                "notes": "",
            }
            if rep_id not in progress["reps"]:
                progress["reps"][rep_id] = default_rep_progress
                changed = True
            else:
                for key, default in default_rep_progress.items():
                    if key not in progress["reps"][rep_id]:
                        progress["reps"][rep_id][key] = default
                        changed = True

    return progress, changed


def _load_progress(manifest: list[dict[str, Any]]) -> dict[str, Any]:
    if PROGRESS_PATH.exists():
        progress = json.loads(PROGRESS_PATH.read_text(encoding="utf-8"))
    else:
        progress = build_initial_progress()
        _save_progress(progress)

    progress, changed = _ensure_progress_shape(progress, manifest)
    if changed:
        _save_progress(progress)
    return progress


def _manifest_map(manifest: list[dict[str, Any]]) -> dict[str, dict[str, Any]]:
    return {item["id"]: item for item in manifest}


def _resolve_rep(rep_id: str, manifest: list[dict[str, Any]]) -> dict[str, Any] | None:
    match = re.fullmatch(r"([a-z]+_\d{3})_(\d{2})", rep_id)
    if not match:
        return None

    kata_id = match.group(1)
    rep_number = int(match.group(2))
    kata = _manifest_map(manifest).get(kata_id)
    if not kata:
        return None
    if rep_number < 1 or rep_number > int(kata["rep_count"]):
        return None

    use_case = kata["use_cases"][rep_number - 1]
    kata_folder = _kata_folder_name(kata)
    rep_path = PROJECT_ROOT / BELT_DIRS[kata["belt"]] / kata_folder / _rep_file_name(rep_number, use_case)
    solution_path = (
        SOLUTIONS_DIR
        / BELT_DIRS[kata["belt"]]
        / kata_folder
        / _solution_file_name(rep_number, use_case)
    )
    return {
        "rep_id": rep_id,
        "kata": kata,
        "rep_number": rep_number,
        "use_case": use_case,
        "tier": 5 if rep_number >= 10 else 4 if rep_number >= 8 else 3 if rep_number >= 6 else 2 if rep_number >= 4 else 1,
        "rep_path": rep_path,
        "solution_path": solution_path,
    }


def _extract_expected_output(rep_path: Path) -> list[str]:
    if not rep_path.exists():
        return []

    lines = rep_path.read_text(encoding="utf-8").splitlines()
    expected: list[str] = []
    in_expected = False
    for line in lines:
        if line.strip() == "# --- Expected Output ---":
            in_expected = True
            continue
        if in_expected:
            if not line.strip():
                break
            if line.startswith("# "):
                expected.append(line[2:])
            elif line.startswith("#"):
                expected.append(line[1:].lstrip())
            else:
                break
    return expected

def _calculate_stripes_for_belt(progress: dict[str, Any], belt_name: str) -> int:
    kata_ids = sorted(
        kata_id for kata_id in progress.get("kata", {}) if kata_id.startswith(f"{belt_name}_")
    )
    if not kata_ids:
        return 0

    stripes = 0
    for start, end in ((1, 3), (4, 5), (6, 7), (8, 9)):
        earned = True
        for kata_id in kata_ids:
            for rep_number in range(start, end + 1):
                rep_id = f"{kata_id}_{rep_number:02d}"
                rep_state = progress.get("reps", {}).get(rep_id, {})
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


def _record_eval_result(progress: dict[str, Any], rep_ref: dict[str, Any], state: str) -> None:
    now_dt = datetime.now().replace(microsecond=0)
    now = now_dt.isoformat()
    rep_id = rep_ref["rep_id"]
    rep_progress = progress["reps"][rep_id]
    kata_id = rep_ref["kata"]["id"]
    kata_progress = progress["kata"][kata_id]
    student = progress["student"]

    rep_progress["attempts"] = int(rep_progress.get("attempts", 0)) + 1
    student["last_session"] = now

    if not kata_progress.get("started_at"):
        kata_progress["started_at"] = now

    if state == "PASS":
        first_time = not rep_progress.get("completed", False)
        rep_progress["completed"] = True
        rep_progress["pass"] = min(3, int(rep_progress.get("pass", 0)) + 1)
        rep_progress["last_completed"] = now
        rep_progress["clean_streak"] = int(rep_progress.get("clean_streak", 0)) + 1
        pass_tier = int(rep_progress.get("pass", 0))
        if pass_tier <= 1:
            delta_days = 1
        elif pass_tier == 2:
            delta_days = 3
        else:
            delta_days = 7
        rep_progress["next_review"] = (now_dt + timedelta(days=delta_days)).isoformat()
        if not rep_progress.get("first_completed"):
            rep_progress["first_completed"] = now
        if first_time:
            student["total_reps_completed"] = int(student.get("total_reps_completed", 0)) + 1

        student["streak"] = int(student.get("streak", 0)) + 1
        student["best_streak"] = max(int(student.get("best_streak", 0)), int(student["streak"]))
        kata_progress["current_rep"] = max(int(kata_progress.get("current_rep", 0)), rep_ref["rep_number"])
        kata_progress["highest_pass"] = max(int(kata_progress.get("highest_pass", 0)), int(rep_progress["pass"]))
    elif state == "FAIL":
        student["streak"] = 0
        rep_progress["clean_streak"] = 0
        kata_progress["current_rep"] = max(int(kata_progress.get("current_rep", 0)), rep_ref["rep_number"])

    rep_ids = [f"{kata_id}_{number:02d}" for number in range(1, int(rep_ref["kata"]["rep_count"]) + 1)]
    completed_all = all(progress["reps"][item]["completed"] for item in rep_ids)
    kata_progress["completed"] = completed_all
    if completed_all and not kata_progress.get("completed_at"):
        kata_progress["completed_at"] = now
        student["total_kata_completed"] = int(student.get("total_kata_completed", 0)) + 1

    belt_name = kata_id.split("_", 1)[0]
    if belt_name in progress.get("belts", {}):
        progress["belts"][belt_name]["stripes_earned"] = _calculate_stripes_for_belt(
            progress, belt_name
        )


def _mark_belt_graduated(progress: dict[str, Any], belt_name: str) -> None:
    now = _now_iso()
    belt_state = progress.get("belts", {}).get(belt_name)
    if not belt_state:
        return

    belt_state["graduated"] = True
    belt_state["status"] = "completed"
    if not belt_state.get("graduated_at"):
        belt_state["graduated_at"] = now

    next_belt = _next_belt_name(belt_name)
    if not next_belt:
        return

    next_state = progress.get("belts", {}).get(next_belt)
    if not next_state:
        return

    if next_state.get("status") == "locked":
        next_state["status"] = "in_progress"
    if not next_state.get("unlocked_at"):
        next_state["unlocked_at"] = now
    if progress.get("student", {}).get("current_belt") == belt_name:
        progress["student"]["current_belt"] = next_belt


def _belt_cards(manifest: list[dict[str, Any]], progress: dict[str, Any]) -> list[dict[str, Any]]:
    cards: list[dict[str, Any]] = []
    for belt_name in BELT_DIRS:
        belt_kata = [kata for kata in manifest if kata["belt"] == belt_name]
        rep_total = sum(int(kata["rep_count"]) for kata in belt_kata)
        rep_completed = 0
        for kata in belt_kata:
            for number in range(1, int(kata["rep_count"]) + 1):
                rep_id = f"{kata['id']}_{number:02d}"
                rep_completed += int(progress["reps"].get(rep_id, {}).get("completed", False))

        pct = int((rep_completed / rep_total) * 100) if rep_total else 0
        belt_progress = progress["belts"].get(belt_name, {})
        cards.append(
            {
                "name": belt_name,
                "display_name": f"{belt_name.title()} Belt",
                "status": belt_progress.get("status", "locked"),
                "stripes": int(belt_progress.get("stripes_earned", 0)),
                "kata_count": len(belt_kata),
                "completion_percent": pct,
            }
        )
    return cards


def _kata_rep_rows(kata: dict[str, Any], progress: dict[str, Any]) -> tuple[list[dict[str, Any]], dict[str, Any] | None]:
    rows: list[dict[str, Any]] = []
    current_row: dict[str, Any] | None = None
    kata_progress = progress["kata"][kata["id"]]

    for number in range(1, int(kata["rep_count"]) + 1):
        rep_id = f"{kata['id']}_{number:02d}"
        use_case = kata["use_cases"][number - 1]
        tier = 5 if number >= 10 else 4 if number >= 8 else 3 if number >= 6 else 2 if number >= 4 else 1
        rep_progress = progress["reps"][rep_id]
        if rep_progress["completed"]:
            status = "completed"
        elif current_row is None:
            status = "current"
        else:
            status = "locked"

        row = {
            "rep_id": rep_id,
            "rep_number": number,
            "use_case": use_case,
            "tier": tier,
            "status": status,
            "attempts": int(rep_progress.get("attempts", 0)),
        }
        rows.append(row)
        if status == "current":
            current_row = row

    if current_row is None and rows:
        current_row = rows[-1]

    if int(kata_progress.get("current_rep", 0)) == 0 and rows:
        kata_progress["current_rep"] = rows[0]["rep_number"]

    return rows, current_row

def initialize_dojo() -> None:
    _ensure_directory_layout()

    if PROGRESS_PATH.exists():
        print("Already initialized")
    else:
        progress = build_initial_progress()
        _save_progress(progress)
        if not PRACTICE_LOG_PATH.exists():
            PRACTICE_LOG_PATH.write_text("", encoding="utf-8")
        print(f"Initialized dojo at {PROJECT_ROOT}")

    scaffold_summary = scaffold_white_belt()
    print(
        "Scaffold summary: "
        f"reps created={scaffold_summary['created_reps']}, "
        f"solutions created={scaffold_summary['created_solutions']}, "
        f"reps skipped={scaffold_summary['skipped_reps']}, "
        f"solutions skipped={scaffold_summary['skipped_solutions']}"
    )


def create_app() -> Flask:
    app = Flask(
        __name__,
        template_folder=str(TEMPLATES_DIR),
        static_folder=str(STATIC_DIR),
    )

    @app.context_processor
    def inject_header() -> dict[str, Any]:
        manifest = _load_manifest()
        progress = _load_progress(manifest)
        current_belt = progress["student"].get("current_belt", "white")
        belt_progress = progress["belts"].get(current_belt, {})
        return {
            "current_belt": current_belt,
            "streak": int(progress["student"].get("streak", 0)),
            "stripes_earned": int(belt_progress.get("stripes_earned", 0)),
        }

    @app.get("/")
    def home() -> str:
        manifest = _load_manifest()
        progress = _load_progress(manifest)
        return render_template("home.html", belt_cards=_belt_cards(manifest, progress))

    @app.get("/belt/<name>")
    def belt_detail(name: str) -> str:
        if name not in BELT_DIRS:
            abort(404)

        manifest = _load_manifest()
        progress = _load_progress(manifest)
        kata_list = [item for item in manifest if item["belt"] == name]
        principle = GOVERNING_PRINCIPLES.get(name, "")
        quote = kata_list[0]["scroll_quote"] if kata_list else BELT_QUOTES.get(name, "")

        kata_rows = []
        for kata in kata_list:
            rows, _ = _kata_rep_rows(kata, progress)
            completed = sum(1 for row in rows if row["status"] == "completed")
            kata_progress = progress["kata"][kata["id"]]
            kata_rows.append(
                {
                    "id": kata["id"],
                    "title": kata["title"],
                    "concept_title": kata["concept_title"],
                    "rep_progress": f"{completed}/{kata['rep_count']}",
                    "retro_status": "Passed" if kata_progress["retro_passed"] else "Pending",
                    "completed": kata_progress["completed"],
                }
            )

        belt_progress = progress["belts"][name]
        return render_template(
            "belt.html",
            belt_name=name,
            belt_display=f"{name.title()} Belt",
            governing_principle=principle,
            belt_quote=quote,
            stripes_earned=int(belt_progress.get("stripes_earned", 0)),
            kata_rows=kata_rows,
        )

    @app.get("/kata/<kata_id>")
    def kata_detail(kata_id: str) -> str:
        manifest = _load_manifest()
        progress = _load_progress(manifest)
        kata = _manifest_map(manifest).get(kata_id)
        if not kata:
            abort(404)

        kata_progress = progress["kata"][kata_id]
        if kata.get("recall_kata_id") and not kata_progress.get("retro_passed"):
            return redirect(url_for("retro_gate", kata_id=kata_id))

        rows, current_row = _kata_rep_rows(kata, progress)
        current_rep_path = ""
        if current_row:
            current_ref = _resolve_rep(current_row["rep_id"], manifest)
            if current_ref:
                current_rep_path = str(current_ref["rep_path"])

        return render_template(
            "kata.html",
            kata=kata,
            rep_rows=rows,
            current_rep_path=current_rep_path,
            retro_passed=kata_progress.get("retro_passed", False),
        )

    @app.get("/kata/<kata_id>/scroll")
    def scroll_view(kata_id: str) -> str:
        manifest = _load_manifest()
        kata = _manifest_map(manifest).get(kata_id)
        if not kata:
            abort(404)
        return render_template("scroll.html", kata=kata)

    @app.get("/kata/<kata_id>/retro")
    def retro_gate(kata_id: str) -> str:
        manifest = _load_manifest()
        progress = _load_progress(manifest)
        kata = _manifest_map(manifest).get(kata_id)
        if not kata:
            abort(404)
        if not kata.get("recall_kata_id"):
            return redirect(url_for("kata_detail", kata_id=kata_id))
        return render_template(
            "retro.html",
            kata=kata,
            retro_attempts=int(progress["kata"][kata_id]["retro_attempts"]),
        )

    @app.post("/kata/<kata_id>/retro")
    def retro_submit(kata_id: str):
        manifest = _load_manifest()
        kata = _manifest_map(manifest).get(kata_id)
        if not kata:
            return jsonify({"passed": False, "message": "Kata not found."}), 404

        payload = request.get_json(silent=True) or {}
        student_code = payload.get("code", "")
        if not isinstance(student_code, str) or not student_code.strip():
            return jsonify({"passed": False, "message": "Submit code to evaluate."}), 400

        result = run_retro_evaluation(kata_id, student_code)
        return jsonify(result)

    @app.get("/rep/<rep_id>")
    def rep_detail(rep_id: str) -> str:
        manifest = _load_manifest()
        progress = _load_progress(manifest)
        rep_ref = _resolve_rep(rep_id, manifest)
        if not rep_ref:
            abort(404)

        expected_output = _extract_expected_output(rep_ref["rep_path"]) if rep_ref["tier"] <= 4 else []
        rep_progress = progress["reps"][rep_id]
        return render_template(
            "rep.html",
            rep=rep_ref,
            expected_output=expected_output,
            rep_path=str(rep_ref["rep_path"]),
            can_view_solution=int(rep_progress.get("attempts", 0)) > 0,
            attempts=int(rep_progress.get("attempts", 0)),
        )

    @app.post("/rep/<rep_id>/evaluate")
    def evaluate_rep(rep_id: str):
        manifest = _load_manifest()
        progress = _load_progress(manifest)
        rep_ref = _resolve_rep(rep_id, manifest)
        if not rep_ref:
            return jsonify({"state": "ERROR", "message": "Rep not found.", "stdout": "", "stderr": ""}), 404

        if rep_ref["rep_number"] >= 10:
            return jsonify(
                {
                    "state": "ERROR",
                    "message": "Rep 10+ uses self-assessment. Submit self-assess instead.",
                    "stdout": "",
                    "stderr": "",
                }
            )

        result = run_evaluation(str(rep_ref["rep_path"]), str(rep_ref["solution_path"]))
        _record_eval_result(progress, rep_ref, result["state"])
        _save_progress(progress)
        return jsonify(result)

    @app.get("/rep/<rep_id>/solution")
    def solution_view(rep_id: str) -> str:
        manifest = _load_manifest()
        progress = _load_progress(manifest)
        rep_ref = _resolve_rep(rep_id, manifest)
        if not rep_ref:
            abort(404)
        if int(progress["reps"][rep_id].get("attempts", 0)) < 1:
            abort(403)
        if not rep_ref["solution_path"].exists():
            abort(404)

        code = rep_ref["solution_path"].read_text(encoding="utf-8")
        return render_template("solution.html", rep=rep_ref, solution_code=code)

    @app.post("/rep/<rep_id>/self-assess")
    def self_assess(rep_id: str):
        manifest = _load_manifest()
        progress = _load_progress(manifest)
        rep_ref = _resolve_rep(rep_id, manifest)
        if not rep_ref:
            return jsonify({"ok": False, "message": "Rep not found."}), 404

        payload = request.get_json(silent=True) or {}
        passed = bool(payload.get("passed", False))
        _record_eval_result(progress, rep_ref, "PASS" if passed else "FAIL")
        _save_progress(progress)
        return jsonify({"ok": True, "passed": passed, "message": "Self-assessment recorded."})

    @app.get("/review")
    def review_queue() -> str:
        manifest = _load_manifest()
        queue = load_review_queue()
        queue_rows: list[dict[str, Any]] = []
        for row in queue:
            rep_ref = _resolve_rep(row["rep_id"], manifest)
            queue_rows.append(
                {
                    "rep_id": row["rep_id"],
                    "next_review": row["next_review"],
                    "rep_path": str(rep_ref["rep_path"]) if rep_ref else "",
                }
            )
        return render_template("review.html", queue=queue_rows)

    @app.get("/randori")
    def randori_launcher() -> str:
        return render_template(
            "randori.html",
            belts=[{"value": belt, "label": f"{belt.title()} Belt"} for belt in BELT_DIRS],
        )

    @app.post("/randori/start")
    def randori_start():
        payload = request.get_json(silent=True) or {}
        format_name = str(payload.get("format", "single"))
        time_limit_seconds = int(payload.get("time_limit_seconds", 900))
        if time_limit_seconds < 60:
            time_limit_seconds = 60

        manifest = _load_manifest()
        progress = _load_progress(manifest)
        belts_input = payload.get("belts")
        selected_belts: list[str] = []
        if isinstance(belts_input, list):
            for belt_name in belts_input:
                if isinstance(belt_name, str):
                    candidate = belt_name.strip().lower()
                    if candidate and candidate not in selected_belts:
                        selected_belts.append(candidate)
        elif isinstance(payload.get("belt"), str):
            selected_belts = [str(payload["belt"]).strip().lower()]

        if not selected_belts:
            selected_belts = [str(progress["student"].get("current_belt", "white"))]

        for belt_name in selected_belts:
            if belt_name not in BELT_DIRS:
                return jsonify({"ok": False, "message": "Invalid belt."}), 400

        if format_name != "cross_belt":
            selected_belts = [selected_belts[0]]

        per_belt_pool: dict[str, list[str]] = {belt_name: [] for belt_name in selected_belts}
        for kata in manifest:
            belt_name = str(kata.get("belt"))
            if belt_name not in per_belt_pool:
                continue
            for number in range(1, int(kata["rep_count"]) + 1):
                rep_id = f"{kata['id']}_{number:02d}"
                if progress["reps"].get(rep_id, {}).get("completed", False):
                    per_belt_pool[belt_name].append(rep_id)

        target_count = {"single": 1, "circuit": 3, "cross_belt": 3, "pressure": 1}.get(format_name, 1)
        reps: list[str] = []
        if format_name == "cross_belt":
            for belt_name in selected_belts:
                belt_pool = per_belt_pool.get(belt_name, [])
                if belt_pool:
                    reps.append(random.choice(belt_pool))

            merged_pool: list[str] = []
            seen: set[str] = set()
            for belt_name in selected_belts:
                for rep_id in per_belt_pool.get(belt_name, []):
                    if rep_id not in seen:
                        merged_pool.append(rep_id)
                        seen.add(rep_id)
            while len(reps) < target_count and len(reps) < len(merged_pool):
                candidate = random.choice(merged_pool)
                if candidate not in reps:
                    reps.append(candidate)
        else:
            primary_pool = per_belt_pool.get(selected_belts[0], [])
            if primary_pool:
                reps = random.sample(primary_pool, k=min(target_count, len(primary_pool)))

        if not reps:
            return jsonify({"ok": False, "message": "No completed reps available for selected belt(s)."}), 400

        session_id = str(uuid.uuid4())
        RANDORI_SESSIONS[session_id] = {
            "session_id": session_id,
            "belt": selected_belts[0],
            "belts": selected_belts,
            "format": format_name,
            "reps": reps,
            "current_index": 0,
            "scores": {},
            "time_limit_seconds": time_limit_seconds,
            "started_at": _now_iso(),
            "finished": False,
            "graduation_passed": False,
        }

        return jsonify(
            {
                "ok": True,
                "session_id": session_id,
                "redirect_url": url_for("randori_session", sid=session_id),
            }
        )

    @app.get("/randori/<sid>")
    def randori_session(sid: str) -> str:
        session = RANDORI_SESSIONS.get(sid)
        if not session:
            abort(404)

        current_rep = None
        if (
            session["reps"]
            and session["current_index"] < len(session["reps"])
            and not session.get("finished", False)
        ):
            current_rep = session["reps"][session["current_index"]]
        return render_template("randori_session.html", session=session, current_rep=current_rep)

    @app.post("/randori/<sid>/score")
    def randori_score(sid: str):
        session = RANDORI_SESSIONS.get(sid)
        if not session:
            return jsonify({"ok": False, "message": "Session not found."}), 404

        payload = request.get_json(silent=True) or {}
        rep_id = payload.get("rep_id")
        stars = int(payload.get("stars", 0))
        if rep_id and rep_id in session.get("reps", []):
            stars = max(1, min(5, stars))
            session["scores"][rep_id] = stars

            manifest = _load_manifest()
            progress = _load_progress(manifest)
            if rep_id in progress.get("reps", {}):
                history = progress["reps"][rep_id].setdefault("randori_scores", [])
                history.append(
                    {
                        "stars": stars,
                        "session_id": sid,
                        "at": _now_iso(),
                    }
                )
                _save_progress(progress)

        finished = bool(payload.get("finished", False))
        if not finished and not session.get("finished", False):
            session["current_index"] += 1
            finished = session["current_index"] >= len(session["reps"])

        graduation_passed = False
        if finished:
            session["finished"] = True
            scores = [int(score) for score in session["scores"].values()]
            final_score = round(sum(scores) / len(scores)) if scores else 0
            session["final_score"] = final_score

            manifest = _load_manifest()
            progress = _load_progress(manifest)
            belt_state = progress.get("belts", {}).get(session["belt"])
            if belt_state is not None:
                belt_state["graduation_randori_score"] = final_score
            _save_progress(progress)

            graduation_passed = check_belt_graduation(session["belt"])
            if graduation_passed:
                progress = _load_progress(manifest)
                _mark_belt_graduated(progress, session["belt"])
                _save_progress(progress)
            session["graduation_passed"] = graduation_passed

        return jsonify(
            {
                "ok": True,
                "finished": finished,
                "next_rep": None if finished else session["reps"][session["current_index"]],
                "graduation_passed": graduation_passed,
            }
        )

    @app.get("/log")
    def practice_log() -> str:
        content = ""
        if PRACTICE_LOG_PATH.exists():
            content = PRACTICE_LOG_PATH.read_text(encoding="utf-8")
        return render_template("log.html", log_content=content, entries=_load_practice_log_entries())

    @app.post("/log/mark-done")
    def mark_done():
        payload = request.get_json(silent=True) or {}
        timestamp = _now_iso()
        entry = {
            "timestamp": timestamp,
            "session_type": str(payload.get("session_type", "Practice")),
            "belt": str(payload.get("belt", "")),
            "kata": str(payload.get("kata", "")),
            "rep": str(payload.get("rep", "")),
            "outcome": str(payload.get("outcome", "")),
            "notes": str(payload.get("notes", "")),
            "next_action": str(payload.get("next_action", "")),
        }
        _append_practice_log_entry(entry)

        rep_id = entry["rep"].strip()
        if rep_id:
            manifest = _load_manifest()
            progress = _load_progress(manifest)
            if rep_id in progress.get("reps", {}):
                progress["reps"][rep_id]["notes"] = entry["notes"]
                _save_progress(progress)

        return jsonify({"ok": True, "message": "Practice log updated.", "timestamp": timestamp})

    @app.get("/progress")
    def progress_api():
        manifest = _load_manifest()
        progress = _load_progress(manifest)
        return jsonify(progress)

    @app.get("/stats")
    def stats() -> str:
        manifest = _load_manifest()
        progress = _load_progress(manifest)
        completed_reps = sum(1 for state in progress["reps"].values() if state["completed"])
        due_reviews = sum(
            1
            for state in progress["reps"].values()
            if (due := _parse_iso(state.get("next_review"))) and due <= datetime.now()
        )
        return render_template(
            "stats.html",
            stats_data={
                "total_reps_completed": completed_reps,
                "total_kata_completed": int(progress["student"].get("total_kata_completed", 0)),
                "current_streak": int(progress["student"].get("streak", 0)),
                "best_streak": int(progress["student"].get("best_streak", 0)),
                "due_reviews": due_reviews,
                "belt_count": len(BELT_DIRS),
            },
        )

    @app.post("/open-in-vscode")
    def open_in_vscode():
        payload = request.get_json(silent=True) or {}
        raw_path = payload.get("filepath", "")
        if not isinstance(raw_path, str) or not raw_path.strip():
            return jsonify({"ok": False, "message": "filepath is required."}), 400

        path = Path(raw_path).expanduser()
        if not path.is_absolute():
            path = (PROJECT_ROOT / path).resolve()
        else:
            path = path.resolve()

        if not path.exists():
            return jsonify({"ok": False, "message": "File not found."}), 404

        subprocess.run(["code", str(path)], check=False)
        return jsonify({"ok": True, "message": f"Opened {path}"})

    @app.errorhandler(403)
    def forbidden(_error):
        return render_template("forbidden.html"), 403

    @app.errorhandler(404)
    def not_found(_error):
        return render_template("not_found.html"), 404

    @app.errorhandler(500)
    def internal_error(_error):
        return render_template("internal_error.html"), 500

    return app


def _open_browser() -> None:
    try:
        webbrowser.open("http://localhost:5000")
    except Exception:
        pass


def run_server() -> None:
    app = create_app()
    timer = threading.Timer(0.8, _open_browser)
    timer.daemon = True
    timer.start()
    app.run(host="127.0.0.1", port=5000, debug=False, use_reloader=False)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="CyberBushido Dojo")
    parser.add_argument("command", nargs="?", choices=["init"], help="Run setup tasks")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    if args.command == "init":
        initialize_dojo()
        return
    run_server()


if __name__ == "__main__":
    main()
