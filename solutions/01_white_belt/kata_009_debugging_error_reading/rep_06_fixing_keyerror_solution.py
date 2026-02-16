# =============================================================================
# SOLUTION - White Belt | Kata 009: Debugging & Error Reading | Rep 06
# =============================================================================

use_case = 'Fixing KeyError'
raw_value = '46'
offset = 6

try:
    parsed = int(raw_value)
    result = parsed + offset
    print(f"{use_case}: {result}")
except ValueError as err:
    print(f"{use_case}: ERROR {err}")
