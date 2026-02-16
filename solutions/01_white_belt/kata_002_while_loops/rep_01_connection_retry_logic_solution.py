# =============================================================================
# SOLUTION - White Belt | Kata 002: While Loops | Rep 01
# =============================================================================

use_case = 'Connection retry logic'
attempt = 1
max_attempts = 4

while attempt <= max_attempts:
    print(f"{use_case} attempt {attempt}")
    attempt += 1
