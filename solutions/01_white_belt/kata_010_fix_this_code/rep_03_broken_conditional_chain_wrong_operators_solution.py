# =============================================================================
# SOLUTION - White Belt | Kata 010: Fix This Code | Rep 03
# =============================================================================

use_case = 'Broken conditional chain (wrong operators)'
ports = [22, 80, 443, 8003]
index = 0
fixed_count = 0

while index < len(ports):
    print(f"{use_case}: port {ports[index]}")
    index += 1
print(f"Errors fixed: {fixed_count}")
