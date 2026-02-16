# =============================================================================
# SOLUTION - White Belt | Kata 007: String Operations & F-strings | Rep 01
# =============================================================================

use_case = 'Log message formatting'
host = 'host-01'
ip_addr = '10.0.1.5'
status = 'allowed'

message = f"{use_case}: {host} {status} {ip_addr}"
print(message)
print(message.upper())
