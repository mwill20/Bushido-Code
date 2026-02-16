# =============================================================================
# SOLUTION - White Belt | Kata 009: Debugging & Error Reading | Rep 08
# =============================================================================

use_case = 'Fixing FileNotFoundError'
raw_value = '48'
offset = 8

try:
    parsed = int(raw_value)
    result = parsed + offset
    print(f"{use_case}: {result}")
except ValueError as err:
    print(f"{use_case}: ERROR {err}")
