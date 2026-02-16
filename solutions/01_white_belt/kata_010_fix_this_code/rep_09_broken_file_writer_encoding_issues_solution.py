# =============================================================================
# SOLUTION - White Belt | Kata 010: Fix This Code | Rep 09
# =============================================================================

use_case = 'Broken file writer (encoding issues)'
ports = [22, 80, 443, 8009]
index = 0
fixed_count = 0

while index < len(ports):
    print(f"{use_case}: port {ports[index]}")
    index += 1
print(f"Errors fixed: {fixed_count}")
