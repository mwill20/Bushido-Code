# =============================================================================
# CyberBushido Dojo - White Belt
# Kata 008: File I/O & Terminal Basics | Rep 03: CSV output
# =============================================================================
# "Tools become real when they can read and leave evidence."
# -----------------------------------------------------------------------------
# Concept: File Reading and Writing
# Use Case: CSV output
# =============================================================================

# --- Data (do not modify) ---
from pathlib import Path
use_case = 'CSV output'
log_lines = ['ALERT', 'OK', 'CASE_03']
artifact_path = Path(__file__).with_name('white_008_rep_03.log')

# --- Your Code (fill in the blanks) ---
artifact_path.write_text('\n'.join(____) + '\n', encoding='utf-8')
loaded_lines = artifact_path.read_text(encoding=____).strip().splitlines()
print(f"{use_case}: {len(loaded_lines)} lines")
print(f"First line: {loaded_lines[____]}")
artifact_path.unlink(missing_ok=True)

# --- Expected Output ---
# CSV output: 3 lines
# First line: ALERT
