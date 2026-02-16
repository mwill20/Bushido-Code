import subprocess
from pathlib import Path
from typing import Any


def normalize_output(output: str) -> str:
    normalized = output.replace("\r\n", "\n").replace("\r", "\n")
    normalized_lines = [line.rstrip() for line in normalized.split("\n")]
    return "\n".join(normalized_lines).strip()


def evaluate_rep(rep_file_path: str, solution_file_path: str) -> dict[str, Any]:
    rep_path = Path(rep_file_path)
    solution_path = Path(solution_file_path)

    if not rep_path.exists():
        return {
            "state": "ERROR",
            "message": "Rep file not found.",
            "stdout": "",
            "stderr": "",
        }
    if not solution_path.exists():
        return {
            "state": "ERROR",
            "message": "Solution file not found.",
            "stdout": "",
            "stderr": "",
        }

    rep_text = rep_path.read_text(encoding="utf-8")
    if "____" in rep_text:
        return {
            "state": "INCOMPLETE",
            "message": "Fill in all blanks before evaluating.",
            "stdout": "",
            "stderr": "",
        }

    try:
        student = subprocess.run(
            ["python", str(rep_path)],
            capture_output=True,
            text=True,
            timeout=10,
        )
    except subprocess.TimeoutExpired:
        return {
            "state": "TIMEOUT",
            "message": "Your code took too long. Check for infinite loops.",
            "stdout": "",
            "stderr": "",
        }

    if student.returncode != 0:
        return {
            "state": "ERROR",
            "message": "Your code raised an error. Read the traceback below.",
            "stdout": student.stdout,
            "stderr": student.stderr,
        }

    try:
        solution = subprocess.run(
            ["python", str(solution_path)],
            capture_output=True,
            text=True,
            timeout=10,
        )
    except subprocess.TimeoutExpired:
        return {
            "state": "ERROR",
            "message": "Reference solution timed out.",
            "stdout": "",
            "stderr": "",
        }

    if solution.returncode != 0:
        return {
            "state": "ERROR",
            "message": "Reference solution failed to execute.",
            "stdout": "",
            "stderr": solution.stderr,
        }

    student_out = normalize_output(student.stdout)
    solution_out = normalize_output(solution.stdout)

    if student_out == solution_out:
        return {
            "state": "PASS",
            "message": "Output matches expected result.",
            "stdout": student.stdout,
            "stderr": student.stderr,
        }

    return {
        "state": "FAIL",
        "message": "Output does not match. Run your code in VS Code and compare to the expected output.",
        "stdout": student.stdout,
        "stderr": student.stderr,
        "expected_stdout": solution.stdout,
    }
