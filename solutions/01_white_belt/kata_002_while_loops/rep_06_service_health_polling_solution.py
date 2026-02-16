# =============================================================================
# SOLUTION - White Belt | Kata 002: While Loops | Rep 06
# =============================================================================

use_case = 'Service health polling'
attempt = 1
max_attempts = 3

while attempt <= max_attempts:
    print(f"{use_case} attempt {attempt}")
    attempt += 1
