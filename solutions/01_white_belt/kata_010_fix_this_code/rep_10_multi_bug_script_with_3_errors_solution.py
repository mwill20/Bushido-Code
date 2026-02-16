# =============================================================================
# SOLUTION - White Belt | Kata 010: Fix This Code | Rep 10
# =============================================================================

use_case = 'Multi-bug script with 3+ errors'
ports = [22, 80, 443, 8010]
index = 0
fixed_count = 0

while index < len(ports):
    print(f"{use_case}: port {ports[index]}")
    index += 1
print(f"Errors fixed: {fixed_count}")
