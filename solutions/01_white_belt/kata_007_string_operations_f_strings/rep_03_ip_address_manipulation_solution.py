# =============================================================================
# SOLUTION - White Belt | Kata 007: String Operations & F-strings | Rep 03
# =============================================================================

use_case = 'IP address manipulation'
host = 'host-03'
ip_addr = '10.0.3.5'
status = 'allowed'

message = f"{use_case}: {host} {status} {ip_addr}"
print(message)
print(message.upper())
