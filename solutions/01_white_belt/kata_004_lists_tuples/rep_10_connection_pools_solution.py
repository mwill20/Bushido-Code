# =============================================================================
# SOLUTION - White Belt | Kata 004: Lists & Tuples | Rep 10
# =============================================================================

use_case = 'Connection pools'
ports = [22, 80, 443]
extra_ports = (8010, 8110)

ports.extend(extra_ports)
first = ports[0]
total = len(ports)
last = ports[-1]
print(f"{use_case}: first={first}")
print(f"Total ports: {total}")
print(f"Last port: {last}")
