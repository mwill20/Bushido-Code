# =============================================================================
# SOLUTION - White Belt | Kata 001: For Loops | Rep 01
# =============================================================================

use_case = 'Port scan iteration'
ports = [22, 80, 443, 8081]

for port in ports:
    print(f"{use_case}: {port}")
