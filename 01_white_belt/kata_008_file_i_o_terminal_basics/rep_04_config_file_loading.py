# =============================================================================
# CyberBushido Dojo - White Belt
# Kata 008: File I/O & Terminal Basics | Rep 04: Config file loading
# =============================================================================
# "Tools become real when they can read and leave evidence."
# -----------------------------------------------------------------------------
# Concept: File Reading and Writing
# Use Case: Config file loading
# =============================================================================

# --- Data (do not modify) ---
from pathlib import Path
use_case = 'Config file loading'
log_lines = ['ALERT', 'OK', 'CASE_04']
artifact_path = Path(__file__).with_name('white_008_rep_04.log')

# --- Your Code (fill in the blanks) ---
with open(____, 'r', encoding=____) as handle:
    lines = handle.readlines()
line_count = ____(____)
print(f"{____}: {____}")

# --- Expected Output ---
# Config file loading: 3 lines
# First line: ALERT
