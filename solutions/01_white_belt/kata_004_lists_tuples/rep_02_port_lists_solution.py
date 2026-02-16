# =============================================================================
# SOLUTION - White Belt | Kata 004: Lists & Tuples | Rep 02
# =============================================================================

use_case = 'Port lists'
ports = [22, 80, 443]
extra_ports = (8002, 8102)

ports.extend(extra_ports)
first = ports[0]
total = len(ports)
last = ports[-1]
print(f"{use_case}: first={first}")
print(f"Total ports: {total}")
print(f"Last port: {last}")
