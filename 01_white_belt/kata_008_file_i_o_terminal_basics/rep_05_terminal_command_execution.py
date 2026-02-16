# =============================================================================
# CyberBushido Dojo - White Belt
# Kata 008: File I/O & Terminal Basics | Rep 05: Terminal command execution
# =============================================================================
# "Tools become real when they can read and leave evidence."
# -----------------------------------------------------------------------------
# Concept: File Reading and Writing
# Use Case: Terminal command execution
# =============================================================================

# --- Data (do not modify) ---
from pathlib import Path
use_case = 'Terminal command execution'
log_lines = ['ALERT', 'OK', 'CASE_05']
artifact_path = Path(__file__).with_name('white_008_rep_05.log')

# --- Your Code (fill in the blanks) ---
with open(____, 'r', encoding=____) as handle:
    lines = handle.readlines()
line_count = ____(____)
print(f"{____}: {____}")

# --- Expected Output ---
# Terminal command execution: 3 lines
# First line: ALERT
