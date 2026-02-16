# =============================================================================
# SOLUTION - White Belt | Kata 001: For Loops | Rep 03
# =============================================================================

use_case = 'Firewall log parsing'
ports = [22, 80, 443, 8083]

for port in ports:
    print(f"{use_case}: {port}")
