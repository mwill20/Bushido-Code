# =============================================================================
# SOLUTION - White Belt | Kata 001: For Loops | Rep 07
# =============================================================================

use_case = 'Network interface listing'
ports = [22, 80, 443, 8087]

for port in ports:
    print(f"{use_case}: {port}")
