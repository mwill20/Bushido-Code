# =============================================================================
# SOLUTION - White Belt | Kata 007: String Operations & F-strings | Rep 05
# =============================================================================

use_case = 'Command building'
host = 'host-05'
ip_addr = '10.0.5.5'
status = 'allowed'

message = f"{use_case}: {host} {status} {ip_addr}"
print(message)
print(message.upper())
