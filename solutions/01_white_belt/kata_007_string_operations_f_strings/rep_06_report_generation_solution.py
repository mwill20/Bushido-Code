# =============================================================================
# SOLUTION - White Belt | Kata 007: String Operations & F-strings | Rep 06
# =============================================================================

use_case = 'Report generation'
host = 'host-06'
ip_addr = '10.0.6.5'
status = 'blocked'

message = f"{use_case}: {host} {status} {ip_addr}"
print(message)
print(message.upper())
