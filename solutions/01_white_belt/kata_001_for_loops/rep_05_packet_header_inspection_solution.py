# =============================================================================
# SOLUTION - White Belt | Kata 001: For Loops | Rep 05
# =============================================================================

use_case = 'Packet header inspection'
ports = [22, 80, 443, 8085]

for port in ports:
    print(f"{use_case}: {port}")
