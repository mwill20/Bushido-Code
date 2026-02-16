# =============================================================================
# SOLUTION - White Belt | Kata 009: Debugging & Error Reading | Rep 02
# =============================================================================

use_case = 'Fixing SyntaxError'
raw_value = '42'
offset = 2

try:
    parsed = int(raw_value)
    result = parsed + offset
    print(f"{use_case}: {result}")
except ValueError as err:
    print(f"{use_case}: ERROR {err}")
