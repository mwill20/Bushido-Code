# =============================================================================
# CyberBushido Dojo - White Belt
# Kata 008: File I/O & Terminal Basics | Rep 02: Writing scan results
# =============================================================================
# "Tools become real when they can read and leave evidence."
# -----------------------------------------------------------------------------
# Concept: File Reading and Writing
# Use Case: Writing scan results
# =============================================================================

# --- Data (do not modify) ---
from pathlib import Path
use_case = 'Writing scan results'
log_lines = ['ALERT', 'OK', 'CASE_02']
artifact_path = Path(__file__).with_name('white_008_rep_02.log')

# --- Your Code (fill in the blanks) ---
artifact_path.write_text('\n'.join(____) + '\n', encoding='utf-8')
loaded_lines = artifact_path.read_text(encoding=____).strip().splitlines()
print(f"{use_case}: {len(loaded_lines)} lines")
print(f"First line: {loaded_lines[____]}")
artifact_path.unlink(missing_ok=True)

# --- Expected Output ---
# Writing scan results: 3 lines
# First line: ALERT
