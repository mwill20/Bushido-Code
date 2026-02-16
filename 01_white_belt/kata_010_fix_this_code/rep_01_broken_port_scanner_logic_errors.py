# =============================================================================
# CyberBushido Dojo - White Belt
# Kata 010: Fix This Code | Rep 01: Broken port scanner (logic errors)
# =============================================================================
# "Calm repairs beat rushed rewrites."
# -----------------------------------------------------------------------------
# Concept: Bug Diagnosis and Repair
# Use Case: Broken port scanner (logic errors)
# =============================================================================

# --- Data (do not modify) ---
use_case = 'Broken port scanner (logic errors)'
ports = [22, 80, 443, 8001]
index = 0
fixed_count = 0

# --- Your Code (fill in the blanks) ---
while index < ____(ports):
    print(f"{use_case}: port {ports[____]}")
    ____ += 1
print(f"Errors fixed: {fixed_count}")

# --- Expected Output ---
# Broken port scanner (logic errors): port 22
# Broken port scanner (logic errors): port 80
# Broken port scanner (logic errors): port 443
# Broken port scanner (logic errors): port 8001
# Errors fixed: 0
