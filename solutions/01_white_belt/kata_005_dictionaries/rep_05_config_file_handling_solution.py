# =============================================================================
# SOLUTION - White Belt | Kata 005: Dictionaries | Rep 05
# =============================================================================

use_case = 'Config file handling'
target_port = 8080
service_map = {22: 'ssh', 80: 'http', 443: 'https', 3306: 'mysql', 8080: 'http-alt'}

service = service_map.get(target_port, 'unknown')
print(f"{use_case}: {target_port}->{service}")
print(f"Known services: {len(service_map)}")
