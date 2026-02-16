# =============================================================================
# SOLUTION - White Belt | Kata 007: String Operations & F-strings | Rep 08
# =============================================================================

use_case = 'Header extraction'
host = 'host-08'
ip_addr = '10.0.8.5'
status = 'blocked'

message = f"{use_case}: {host} {status} {ip_addr}"
print(message)
print(message.upper())
