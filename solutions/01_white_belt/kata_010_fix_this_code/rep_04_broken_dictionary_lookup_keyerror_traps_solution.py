# =============================================================================
# SOLUTION - White Belt | Kata 010: Fix This Code | Rep 04
# =============================================================================

use_case = 'Broken dictionary lookup (KeyError traps)'
ports = [22, 80, 443, 8004]
index = 0
fixed_count = 0

while index < len(ports):
    print(f"{use_case}: port {ports[index]}")
    index += 1
print(f"Errors fixed: {fixed_count}")
