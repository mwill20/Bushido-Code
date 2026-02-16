# =============================================================================
# SOLUTION - White Belt | Kata 001: For Loops | Rep 06
# =============================================================================

use_case = 'Open port enumeration'
ports = [22, 80, 443, 8086]

for port in ports:
    print(f"{use_case}: {port}")
