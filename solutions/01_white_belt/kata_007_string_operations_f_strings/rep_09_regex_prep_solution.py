# =============================================================================
# SOLUTION - White Belt | Kata 007: String Operations & F-strings | Rep 09
# =============================================================================

use_case = 'Regex prep'
host = 'host-09'
ip_addr = '10.0.9.5'
status = 'allowed'

message = f"{use_case}: {host} {status} {ip_addr}"
print(message)
print(message.upper())
