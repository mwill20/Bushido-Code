# =============================================================================
# SOLUTION - White Belt | Kata 009: Debugging & Error Reading | Rep 05
# =============================================================================

use_case = 'Fixing IndexError'
raw_value = '45'
offset = 5

try:
    parsed = int(raw_value)
    result = parsed + offset
    print(f"{use_case}: {result}")
except ValueError as err:
    print(f"{use_case}: ERROR {err}")
