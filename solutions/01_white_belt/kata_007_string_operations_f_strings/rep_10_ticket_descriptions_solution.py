# =============================================================================
# SOLUTION - White Belt | Kata 007: String Operations & F-strings | Rep 10
# =============================================================================

use_case = 'Ticket descriptions'
host = 'host-10'
ip_addr = '10.0.10.5'
status = 'blocked'

message = f"{use_case}: {host} {status} {ip_addr}"
print(message)
print(message.upper())
