# =============================================================================
# CyberBushido Dojo - White Belt
# Kata 010: Fix This Code | Rep 03: Broken conditional chain (wrong operators)
# =============================================================================
# "Calm repairs beat rushed rewrites."
# -----------------------------------------------------------------------------
# Concept: Bug Diagnosis and Repair
# Use Case: Broken conditional chain (wrong operators)
# =============================================================================

# --- Data (do not modify) ---
use_case = 'Broken conditional chain (wrong operators)'
ports = [22, 80, 443, 8003]
index = 0
fixed_count = 0

# --- Your Code (fill in the blanks) ---
while index < ____(ports):
    print(f"{use_case}: port {ports[____]}")
    ____ += 1
print(f"Errors fixed: {fixed_count}")

# --- Expected Output ---
# Broken conditional chain (wrong operators): port 22
# Broken conditional chain (wrong operators): port 80
# Broken conditional chain (wrong operators): port 443
# Broken conditional chain (wrong operators): port 8003
# Errors fixed: 0
