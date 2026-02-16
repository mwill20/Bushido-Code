# =============================================================================
# SOLUTION - White Belt | Kata 009: Debugging & Error Reading | Rep 03
# =============================================================================

use_case = 'Fixing NameError'
raw_value = '43'
offset = 3

try:
    parsed = int(raw_value)
    result = parsed + offset
    print(f"{use_case}: {result}")
except ValueError as err:
    print(f"{use_case}: ERROR {err}")
