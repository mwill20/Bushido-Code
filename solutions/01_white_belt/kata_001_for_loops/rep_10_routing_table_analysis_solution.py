# =============================================================================
# SOLUTION - White Belt | Kata 001: For Loops | Rep 10
# =============================================================================

use_case = 'Routing table analysis'
ports = [22, 80, 443, 8090]

for port in ports:
    print(f"{use_case}: {port}")
