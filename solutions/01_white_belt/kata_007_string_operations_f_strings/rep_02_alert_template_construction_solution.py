# =============================================================================
# SOLUTION - White Belt | Kata 007: String Operations & F-strings | Rep 02
# =============================================================================

use_case = 'Alert template construction'
host = 'host-02'
ip_addr = '10.0.2.5'
status = 'blocked'

message = f"{use_case}: {host} {status} {ip_addr}"
print(message)
print(message.upper())
