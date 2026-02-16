# =============================================================================
# SOLUTION - White Belt | Kata 008: File I/O & Terminal Basics | Rep 09
# =============================================================================

from pathlib import Path
use_case = 'Directory traversal'
log_lines = ['ALERT', 'OK', 'CASE_09']
artifact_path = Path(__file__).with_name('white_008_rep_09.log')

artifact_path.write_text('\n'.join(log_lines) + '\n', encoding='utf-8')
loaded_lines = artifact_path.read_text(encoding='utf-8').strip().splitlines()
print(f"{use_case}: {len(loaded_lines)} lines")
print(f"First line: {loaded_lines[0]}")
artifact_path.unlink(missing_ok=True)
