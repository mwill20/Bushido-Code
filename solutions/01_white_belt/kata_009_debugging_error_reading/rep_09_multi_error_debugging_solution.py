# =============================================================================
# SOLUTION - White Belt | Kata 009: Debugging & Error Reading | Rep 09
# =============================================================================

use_case = 'Multi-error debugging'
raw_value = '49'
offset = 9

try:
    parsed = int(raw_value)
    result = parsed + offset
    print(f"{use_case}: {result}")
except ValueError as err:
    print(f"{use_case}: ERROR {err}")
