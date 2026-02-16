# =============================================================================
# SOLUTION - White Belt | Kata 009: Debugging & Error Reading | Rep 01
# =============================================================================

use_case = 'Reading tracebacks'
raw_value = '41'
offset = 1

try:
    parsed = int(raw_value)
    result = parsed + offset
    print(f"{use_case}: {result}")
except ValueError as err:
    print(f"{use_case}: ERROR {err}")
