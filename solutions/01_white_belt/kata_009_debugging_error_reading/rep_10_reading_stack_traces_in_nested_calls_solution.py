# =============================================================================
# SOLUTION - White Belt | Kata 009: Debugging & Error Reading | Rep 10
# =============================================================================

use_case = 'Reading stack traces in nested calls'
raw_value = '50'
offset = 10

try:
    parsed = int(raw_value)
    result = parsed + offset
    print(f"{use_case}: {result}")
except ValueError as err:
    print(f"{use_case}: ERROR {err}")
