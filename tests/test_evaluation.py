from pathlib import Path

from evaluation import evaluate_rep, normalize_output


def _write_script(path: Path, code: str) -> None:
    path.write_text(code, encoding="utf-8")


def test_evaluate_rep_pass(tmp_path: Path) -> None:
    rep = tmp_path / "rep.py"
    sol = tmp_path / "sol.py"
    _write_script(rep, "print('ok')")
    _write_script(sol, "print('ok')")

    result = evaluate_rep(str(rep), str(sol))
    assert result["state"] == "PASS"


def test_evaluate_rep_fail_contains_both_outputs(tmp_path: Path) -> None:
    rep = tmp_path / "rep.py"
    sol = tmp_path / "sol.py"
    _write_script(rep, "print('student')")
    _write_script(sol, "print('solution')")

    result = evaluate_rep(str(rep), str(sol))
    assert result["state"] == "FAIL"
    assert "student" in result["stdout"]
    assert "solution" in result["expected_stdout"]


def test_evaluate_rep_error_returns_traceback(tmp_path: Path) -> None:
    rep = tmp_path / "rep.py"
    sol = tmp_path / "sol.py"
    _write_script(rep, "1/0")
    _write_script(sol, "print('ok')")

    result = evaluate_rep(str(rep), str(sol))
    assert result["state"] == "ERROR"
    assert "ZeroDivisionError" in result["stderr"]


def test_evaluate_rep_timeout(tmp_path: Path) -> None:
    rep = tmp_path / "rep.py"
    sol = tmp_path / "sol.py"
    _write_script(rep, "while True:\n    pass\n")
    _write_script(sol, "print('ok')")

    result = evaluate_rep(str(rep), str(sol))
    assert result["state"] == "TIMEOUT"


def test_evaluate_rep_incomplete(tmp_path: Path) -> None:
    rep = tmp_path / "rep.py"
    sol = tmp_path / "sol.py"
    _write_script(rep, "value = ____\nprint(value)\n")
    _write_script(sol, "print('ok')")

    result = evaluate_rep(str(rep), str(sol))
    assert result["state"] == "INCOMPLETE"


def test_normalization_handles_crlf_and_trailing_whitespace() -> None:
    left = "alpha  \r\nbeta\t \r\n"
    right = "\nalpha\nbeta\n\n"
    assert normalize_output(left) == normalize_output(right)
    assert normalize_output(left) == "alpha\nbeta"


def test_evaluate_rep_normalization_passes_on_newline_style(tmp_path: Path) -> None:
    rep = tmp_path / "rep.py"
    sol = tmp_path / "sol.py"
    _write_script(rep, "import sys\nsys.stdout.write('line1\\nline2  \\n')\n")
    _write_script(sol, "import sys\nsys.stdout.write('line1\\nline2\\n')\n")

    result = evaluate_rep(str(rep), str(sol))
    assert result["state"] == "PASS"


def test_all_solution_files_pass_self_evaluation() -> None:
    solution_files = sorted(
        Path("solutions").glob("01_white_belt/kata_*/*_solution.py")
    )
    assert len(solution_files) == 100

    failed = []
    for solution_file in solution_files:
        result = evaluate_rep(str(solution_file), str(solution_file))
        if result["state"] != "PASS":
            failed.append((solution_file, result))

    assert not failed
