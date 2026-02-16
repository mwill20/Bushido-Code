# =============================================================================
# SOLUTION - White Belt | Kata 009: Debugging & Error Reading | Rep 07
# =============================================================================

use_case = 'Fixing ValueError'
raw_value = '47'
offset = 7

try:
    parsed = int(raw_value)
    result = parsed + offset
    print(f"{use_case}: {result}")
except ValueError as err:
    print(f"{use_case}: ERROR {err}")
