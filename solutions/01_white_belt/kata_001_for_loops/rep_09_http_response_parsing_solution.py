# =============================================================================
# SOLUTION - White Belt | Kata 001: For Loops | Rep 09
# =============================================================================

use_case = 'HTTP response parsing'
ports = [22, 80, 443, 8089]

for port in ports:
    print(f"{use_case}: {port}")
