# =============================================================================
# SOLUTION - White Belt | Kata 007: String Operations & F-strings | Rep 07
# =============================================================================

use_case = 'Hash formatting'
host = 'host-07'
ip_addr = '10.0.7.5'
status = 'allowed'

message = f"{use_case}: {host} {status} {ip_addr}"
print(message)
print(message.upper())
