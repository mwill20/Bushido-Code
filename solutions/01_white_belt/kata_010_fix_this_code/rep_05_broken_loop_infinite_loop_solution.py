# =============================================================================
# SOLUTION - White Belt | Kata 010: Fix This Code | Rep 05
# =============================================================================

use_case = 'Broken loop (infinite loop)'
ports = [22, 80, 443, 8005]
index = 0
fixed_count = 0

while index < len(ports):
    print(f"{use_case}: port {ports[index]}")
    index += 1
print(f"Errors fixed: {fixed_count}")
