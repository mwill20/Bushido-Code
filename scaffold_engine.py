import json
import re
from pathlib import Path
from typing import Any

from config import BELT_DIRS, MANIFEST_PATH, PROJECT_ROOT, SOLUTIONS_DIR

HEADER_BAR = "# " + ("=" * 77)
HEADER_RULE = "# " + ("-" * 77)

TIER2_TEMPLATES = {
    "white_001": (
        "for ____ in ____:\n"
        "    print(f\"{____}: {____}\")\n"
        "total = len(____)\n"
        "print(f\"Total: {____}\")"
    ),
    "white_002": (
        "counter = 1\n"
        "while ____ <= ____:\n"
        "    print(f\"{____} attempt {____}\")\n"
        "    ____ += 1\n"
        "print(f\"Done: {____}\")"
    ),
    "white_003": (
        "if ____ == 'high':\n"
        "    action = ____\n"
        "elif ____ == 'medium':\n"
        "    action = ____\n"
        "else:\n"
        "    action = ____\n"
        "print(f\"{____}: {action}\")"
    ),
    "white_004": (
        "ports.extend(____)\n"
        "first = ____[0]\n"
        "total = len(____)\n"
        "print(f\"{____}: first={____}, total={____}\")"
    ),
    "white_005": (
        "if ____ in ____:\n"
        "    service = ____[____]\n"
        "else:\n"
        "    service = ____\n"
        "print(f\"{____}: {service}\")"
    ),
    "white_006": (
        "unique_items = ____(scan_ports)\n"
        "missing = required_ports - ____\n"
        "count = len(____)\n"
        "print(f\"{____}: {sorted(____)}\")\n"
        "print(f\"Missing: {count}\")"
    ),
    "white_007": (
        "message = f\"Host {____} reported from {____}\"\n"
        "upper_msg = ____.____()\n"
        "print(____)\n"
        "print(____)"
    ),
    "white_008": (
        "with open(____, 'r', encoding=____) as handle:\n"
        "    lines = handle.readlines()\n"
        "line_count = ____(____)\n"
        "print(f\"{____}: {____}\")"
    ),
    "white_009": (
        "try:\n"
        "    print(f\"User: {____}\")\n"
        "except ____ as err:\n"
        "    error_name = ____.____\n"
        "    print(f\"{____}: {____}\")"
    ),
    "white_010": (
        "for idx in range(len(ports) + ____):\n"
        "    try:\n"
        "        print(f\"{____}: {ports[____]}\")\n"
        "    except ____:\n"
        "        ____ += 1\n"
        "print(f\"Errors: {____}\")"
    ),
}

TIER1_TEMPLATES = {
    "white_001": (
        "for ____ in ____:\n"
        "    print(f\"{use_case}: {____}\")"
    ),
    "white_002": (
        "while ____ <= ____:\n"
        "    print(f\"{use_case} attempt {____}\")\n"
        "    ____ += 1"
    ),
    "white_003": (
        "if severity == ____:\n"
        "    action = 'ESCALATE'\n"
        "elif severity == ____:\n"
        "    action = 'INVESTIGATE'\n"
        "else:\n"
        "    action = ____\n"
        "print(f\"{use_case}: {action}\")"
    ),
    "white_004": (
        "ports.extend(____)\n"
        "first = ports[0]\n"
        "total = len(ports)\n"
        "print(f\"{use_case}: first={____}\")\n"
        "print(f\"Total ports: {____}\")\n"
        "print(f\"Last port: {ports[____]}\")"
    ),
    "white_005": (
        "service = service_map.get(____, 'unknown')\n"
        "print(f\"{use_case}: {target_port}->{____}\")\n"
        "print(f\"Known services: {____(service_map)}\")"
    ),
    "white_006": (
        "unique_ips = ____(observed_ips)\n"
        "shared = sorted(unique_ips & ____)\n"
        "shared_text = ', '.join(shared) if shared else 'none'\n"
        "print(f\"{use_case}: unique={len(____)}\")"
        "\nprint(f\"Shared threat IPs: {shared_text}\")"
    ),
    "white_007": (
        "message = f\"{use_case}: {____} {status} {____}\"\n"
        "print(____)\n"
        "print(message.____())"
    ),
    "white_008": (
        "artifact_path.write_text('\\n'.join(____) + '\\n', encoding='utf-8')\n"
        "loaded_lines = artifact_path.read_text(encoding=____).strip().splitlines()\n"
        "print(f\"{use_case}: {len(loaded_lines)} lines\")\n"
        "print(f\"First line: {loaded_lines[____]}\")\n"
        "artifact_path.unlink(missing_ok=True)"
    ),
    "white_009": (
        "try:\n"
        "    parsed = ____(raw_value)\n"
        "    result = parsed + ____\n"
        "    print(f\"{use_case}: {____}\")\n"
        "except ValueError as err:\n"
        "    print(f\"{use_case}: ERROR {err}\")"
    ),
    "white_010": (
        "while index < ____(ports):\n"
        "    print(f\"{use_case}: port {ports[____]}\")\n"
        "    ____ += 1\n"
        "print(f\"Errors fixed: {fixed_count}\")"
    ),
}


def _slugify(value: str) -> str:
    text = value.lower()
    text = re.sub(r"[^a-z0-9]+", "_", text)
    text = re.sub(r"_+", "_", text).strip("_")
    return text


def _belt_display_name(belt_name: str) -> str:
    return f"{belt_name.capitalize()} Belt"


def _tier_for_rep(rep_number: int) -> int:
    if rep_number <= 3:
        return 1
    if rep_number <= 5:
        return 2
    if rep_number <= 7:
        return 3
    if rep_number <= 9:
        return 4
    return 5


def _build_header(kata: dict[str, Any], rep_number: int, use_case: str) -> list[str]:
    belt_name = _belt_display_name(kata["belt"])
    return [
        HEADER_BAR,
        f"# CyberBushido Dojo - {belt_name}",
        f"# Kata {kata['order']:03d}: {kata['title']} | Rep {rep_number:02d}: {use_case}",
        HEADER_BAR,
        f"# \"{kata['scroll_quote']}\"",
        HEADER_RULE,
        f"# Concept: {kata['concept_title']}",
        f"# Use Case: {use_case}",
        HEADER_BAR,
        "",
    ]


def _rep10_brief(kata: dict[str, Any], use_case: str) -> str:
    return (
        f"# Build a blank-screen solution for '{use_case}' using "
        f"{kata['concept_title']} and print clear, deterministic output."
    )


def _render_rep_file(
    kata: dict[str, Any],
    rep_number: int,
    use_case: str,
    data_lines: list[str],
    expected_lines: list[str],
) -> str:
    tier = _tier_for_rep(rep_number)
    lines = _build_header(kata, rep_number, use_case)

    if tier == 5:
        lines.append(_rep10_brief(kata, use_case))
        lines.append("")
        return "\n".join(lines)

    lines.extend(
        [
            "# --- Data (do not modify) ---",
            *data_lines,
            "",
        ]
    )

    if tier == 1:
        lines.extend(
            [
                "# --- Your Code (fill in the blanks) ---",
                TIER1_TEMPLATES[kata["id"]],
                "",
            ]
        )
    elif tier == 2:
        lines.extend(
            [
                "# --- Your Code (fill in the blanks) ---",
                TIER2_TEMPLATES[kata["id"]],
                "",
            ]
        )
    elif tier == 3:
        lines.extend(
            [
                "# --- Your Code ---",
                "# Step 1: Inspect the data and identify the values you need.",
                f"# Step 2: Apply {kata['concept_title']} to this use case.",
                "# Step 3: Build the output in the exact format below.",
                "# Step 4: Keep variable names readable and deterministic.",
                "# YOUR CODE HERE",
                "",
            ]
        )
    else:
        lines.extend(
            [
                "# --- Your Code ---",
                f"# Use the provided data and apply {kata['concept_title']}.",
                "# Print output that exactly matches the expected block.",
                "# YOUR CODE HERE",
                "",
            ]
        )

    lines.append("# --- Expected Output ---")
    for output_line in expected_lines:
        lines.append(f"# {output_line}")
    lines.append("")
    return "\n".join(lines)


def _render_solution_file(
    kata: dict[str, Any],
    rep_number: int,
    data_lines: list[str],
    solution_lines: list[str],
) -> str:
    belt_name = _belt_display_name(kata["belt"])
    lines = [
        HEADER_BAR,
        (
            f"# SOLUTION - {belt_name} | Kata {kata['order']:03d}: "
            f"{kata['title']} | Rep {rep_number:02d}"
        ),
        HEADER_BAR,
        "",
        *data_lines,
        "",
        *solution_lines,
        "",
    ]
    return "\n".join(lines)


def _build_logic_payload(
    kata_id: str, rep_number: int, use_case: str
) -> tuple[list[str], list[str], list[str]]:
    if kata_id == "white_001":
        ports = [22, 80, 443, 8080 + rep_number]
        data = [
            f"use_case = {use_case!r}",
            f"ports = {ports!r}",
        ]
        solution = [
            "for port in ports:",
            "    print(f\"{use_case}: {port}\")",
        ]
        expected = [f"{use_case}: {port}" for port in ports]
        return data, solution, expected

    if kata_id == "white_002":
        max_attempts = 3 + (rep_number % 2)
        data = [
            f"use_case = {use_case!r}",
            "attempt = 1",
            f"max_attempts = {max_attempts}",
        ]
        solution = [
            "while attempt <= max_attempts:",
            "    print(f\"{use_case} attempt {attempt}\")",
            "    attempt += 1",
        ]
        expected = [
            f"{use_case} attempt {i}" for i in range(1, max_attempts + 1)
        ]
        return data, solution, expected

    if kata_id == "white_003":
        severity_levels = ["low", "medium", "high"]
        severity = severity_levels[(rep_number - 1) % len(severity_levels)]
        data = [
            f"use_case = {use_case!r}",
            f"severity = {severity!r}",
        ]
        solution = [
            "if severity == 'high':",
            "    action = 'ESCALATE'",
            "elif severity == 'medium':",
            "    action = 'INVESTIGATE'",
            "else:",
            "    action = 'MONITOR'",
            "print(f\"{use_case}: {action}\")",
        ]
        if severity == "high":
            action = "ESCALATE"
        elif severity == "medium":
            action = "INVESTIGATE"
        else:
            action = "MONITOR"
        expected = [f"{use_case}: {action}"]
        return data, solution, expected

    if kata_id == "white_004":
        extra_ports = (8000 + rep_number, 8100 + rep_number)
        data = [
            f"use_case = {use_case!r}",
            "ports = [22, 80, 443]",
            f"extra_ports = {extra_ports!r}",
        ]
        solution = [
            "ports.extend(extra_ports)",
            "first = ports[0]",
            "total = len(ports)",
            "last = ports[-1]",
            "print(f\"{use_case}: first={first}\")",
            "print(f\"Total ports: {total}\")",
            "print(f\"Last port: {last}\")",
        ]
        expected = [
            f"{use_case}: first=22",
            "Total ports: 5",
            f"Last port: {extra_ports[-1]}",
        ]
        return data, solution, expected

    if kata_id == "white_005":
        lookup_ports = [22, 80, 443, 3306, 8080]
        target_port = lookup_ports[(rep_number - 1) % len(lookup_ports)]
        service_map = {
            22: "ssh",
            80: "http",
            443: "https",
            3306: "mysql",
            8080: "http-alt",
        }
        data = [
            f"use_case = {use_case!r}",
            f"target_port = {target_port}",
            f"service_map = {service_map!r}",
        ]
        solution = [
            "service = service_map.get(target_port, 'unknown')",
            "print(f\"{use_case}: {target_port}->{service}\")",
            "print(f\"Known services: {len(service_map)}\")",
        ]
        expected = [
            f"{use_case}: {target_port}->{service_map[target_port]}",
            f"Known services: {len(service_map)}",
        ]
        return data, solution, expected

    if kata_id == "white_006":
        src = f"10.0.{rep_number}.10"
        duplicate = f"10.0.{rep_number}.11"
        threat_static = "10.0.99.99"
        data = [
            f"use_case = {use_case!r}",
            f"observed_ips = ['{src}', '{duplicate}', '{duplicate}', '{threat_static}']",
            f"threat_feed = {{'{threat_static}', '10.0.42.42'}}",
        ]
        solution = [
            "unique_ips = set(observed_ips)",
            "shared = sorted(unique_ips & threat_feed)",
            "shared_text = ', '.join(shared) if shared else 'none'",
            "print(f\"{use_case}: unique={len(unique_ips)}\")",
            "print(f\"Shared threat IPs: {shared_text}\")",
        ]
        expected = [
            f"{use_case}: unique=3",
            f"Shared threat IPs: {threat_static}",
        ]
        return data, solution, expected

    if kata_id == "white_007":
        host = f"host-{rep_number:02d}"
        ip_addr = f"10.0.{rep_number}.5"
        status = "blocked" if rep_number % 2 == 0 else "allowed"
        message = f"{use_case}: {host} {status} {ip_addr}"
        data = [
            f"use_case = {use_case!r}",
            f"host = {host!r}",
            f"ip_addr = {ip_addr!r}",
            f"status = {status!r}",
        ]
        solution = [
            "message = f\"{use_case}: {host} {status} {ip_addr}\"",
            "print(message)",
            "print(message.upper())",
        ]
        expected = [message, message.upper()]
        return data, solution, expected

    if kata_id == "white_008":
        artifact_name = f"white_008_rep_{rep_number:02d}.log"
        case_line = f"CASE_{rep_number:02d}"
        data = [
            "from pathlib import Path",
            f"use_case = {use_case!r}",
            "log_lines = ['ALERT', 'OK', " + repr(case_line) + "]",
            f"artifact_path = Path(__file__).with_name({artifact_name!r})",
        ]
        solution = [
            "artifact_path.write_text('\\n'.join(log_lines) + '\\n', encoding='utf-8')",
            "loaded_lines = artifact_path.read_text(encoding='utf-8').strip().splitlines()",
            "print(f\"{use_case}: {len(loaded_lines)} lines\")",
            "print(f\"First line: {loaded_lines[0]}\")",
            "artifact_path.unlink(missing_ok=True)",
        ]
        expected = [f"{use_case}: 3 lines", "First line: ALERT"]
        return data, solution, expected

    if kata_id == "white_009":
        raw_value = str(40 + rep_number)
        data = [
            f"use_case = {use_case!r}",
            f"raw_value = {raw_value!r}",
            f"offset = {rep_number}",
        ]
        solution = [
            "try:",
            "    parsed = int(raw_value)",
            "    result = parsed + offset",
            "    print(f\"{use_case}: {result}\")",
            "except ValueError as err:",
            "    print(f\"{use_case}: ERROR {err}\")",
        ]
        expected = [f"{use_case}: {int(raw_value) + rep_number}"]
        return data, solution, expected

    if kata_id == "white_010":
        dynamic_port = 8000 + rep_number
        data = [
            f"use_case = {use_case!r}",
            f"ports = [22, 80, 443, {dynamic_port}]",
            "index = 0",
            "fixed_count = 0",
        ]
        solution = [
            "while index < len(ports):",
            "    print(f\"{use_case}: port {ports[index]}\")",
            "    index += 1",
            "print(f\"Errors fixed: {fixed_count}\")",
        ]
        expected = [
            f"{use_case}: port 22",
            f"{use_case}: port 80",
            f"{use_case}: port 443",
            f"{use_case}: port {dynamic_port}",
            "Errors fixed: 0",
        ]
        return data, solution, expected

    raise ValueError(f"Unsupported kata id: {kata_id}")


def _kata_folder_name(kata: dict[str, Any]) -> str:
    return f"kata_{kata['order']:03d}_{_slugify(kata['title'])}"


def _rep_file_name(rep_number: int, use_case: str) -> str:
    return f"rep_{rep_number:02d}_{_slugify(use_case)}.py"


def _solution_file_name(rep_number: int, use_case: str) -> str:
    return f"rep_{rep_number:02d}_{_slugify(use_case)}_solution.py"


def scaffold_white_belt() -> dict[str, int]:
    if not MANIFEST_PATH.exists():
        raise FileNotFoundError(f"Manifest not found: {MANIFEST_PATH}")

    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    created_reps = 0
    created_solutions = 0
    skipped_reps = 0
    skipped_solutions = 0

    for kata in manifest:
        if kata.get("belt") != "white":
            continue

        belt_dir = PROJECT_ROOT / BELT_DIRS[kata["belt"]]
        kata_dir = belt_dir / _kata_folder_name(kata)
        solution_kata_dir = SOLUTIONS_DIR / BELT_DIRS[kata["belt"]] / _kata_folder_name(kata)
        kata_dir.mkdir(parents=True, exist_ok=True)
        solution_kata_dir.mkdir(parents=True, exist_ok=True)

        for rep_number in range(1, kata["rep_count"] + 1):
            use_case = kata["use_cases"][rep_number - 1]
            data_lines, solution_lines, expected_lines = _build_logic_payload(
                kata["id"], rep_number, use_case
            )

            rep_path = kata_dir / _rep_file_name(rep_number, use_case)
            solution_path = solution_kata_dir / _solution_file_name(rep_number, use_case)

            if rep_path.exists():
                skipped_reps += 1
            else:
                rep_content = _render_rep_file(
                    kata=kata,
                    rep_number=rep_number,
                    use_case=use_case,
                    data_lines=data_lines,
                    expected_lines=expected_lines,
                )
                rep_path.write_text(rep_content, encoding="utf-8")
                created_reps += 1

            if solution_path.exists():
                skipped_solutions += 1
            else:
                solution_content = _render_solution_file(
                    kata=kata,
                    rep_number=rep_number,
                    data_lines=data_lines,
                    solution_lines=solution_lines,
                )
                solution_path.write_text(solution_content, encoding="utf-8")
                created_solutions += 1

    return {
        "created_reps": created_reps,
        "created_solutions": created_solutions,
        "skipped_reps": skipped_reps,
        "skipped_solutions": skipped_solutions,
    }
