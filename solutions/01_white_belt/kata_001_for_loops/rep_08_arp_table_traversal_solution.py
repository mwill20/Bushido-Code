# =============================================================================
# SOLUTION - White Belt | Kata 001: For Loops | Rep 08
# =============================================================================

use_case = 'ARP table traversal'
ports = [22, 80, 443, 8088]

for port in ports:
    print(f"{use_case}: {port}")
