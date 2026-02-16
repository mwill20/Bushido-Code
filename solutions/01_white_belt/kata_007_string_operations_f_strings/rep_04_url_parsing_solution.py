# =============================================================================
# SOLUTION - White Belt | Kata 007: String Operations & F-strings | Rep 04
# =============================================================================

use_case = 'URL parsing'
host = 'host-04'
ip_addr = '10.0.4.5'
status = 'blocked'

message = f"{use_case}: {host} {status} {ip_addr}"
print(message)
print(message.upper())
