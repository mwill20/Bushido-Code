# =============================================================================
# SOLUTION - White Belt | Kata 010: Fix This Code | Rep 08
# =============================================================================

use_case = 'Broken set operations (wrong method)'
ports = [22, 80, 443, 8008]
index = 0
fixed_count = 0

while index < len(ports):
    print(f"{use_case}: port {ports[index]}")
    index += 1
print(f"Errors fixed: {fixed_count}")
