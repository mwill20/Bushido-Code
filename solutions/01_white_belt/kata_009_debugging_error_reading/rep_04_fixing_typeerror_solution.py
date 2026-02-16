# =============================================================================
# SOLUTION - White Belt | Kata 009: Debugging & Error Reading | Rep 04
# =============================================================================

use_case = 'Fixing TypeError'
raw_value = '44'
offset = 4

try:
    parsed = int(raw_value)
    result = parsed + offset
    print(f"{use_case}: {result}")
except ValueError as err:
    print(f"{use_case}: ERROR {err}")
