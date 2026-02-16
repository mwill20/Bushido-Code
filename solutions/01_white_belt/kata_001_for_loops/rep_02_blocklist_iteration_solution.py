# =============================================================================
# SOLUTION - White Belt | Kata 001: For Loops | Rep 02
# =============================================================================

use_case = 'Blocklist iteration'
ports = [22, 80, 443, 8082]

for port in ports:
    print(f"{use_case}: {port}")
