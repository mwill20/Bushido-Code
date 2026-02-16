# =============================================================================
# CyberBushido Dojo - White Belt
# Kata 010: Fix This Code | Rep 02: Broken file parser (off-by-one)
# =============================================================================
# "Calm repairs beat rushed rewrites."
# -----------------------------------------------------------------------------
# Concept: Bug Diagnosis and Repair
# Use Case: Broken file parser (off-by-one)
# =============================================================================

# --- Data (do not modify) ---
use_case = 'Broken file parser (off-by-one)'
ports = [22, 80, 443, 8002]
index = 0
fixed_count = 0

# --- Your Code (fill in the blanks) ---
while index < ____(ports):
    print(f"{use_case}: port {ports[____]}")
    ____ += 1
print(f"Errors fixed: {fixed_count}")

# --- Expected Output ---
# Broken file parser (off-by-one): port 22
# Broken file parser (off-by-one): port 80
# Broken file parser (off-by-one): port 443
# Broken file parser (off-by-one): port 8002
# Errors fixed: 0
