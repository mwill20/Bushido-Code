# =============================================================================
# CyberBushido Dojo - White Belt
# Kata 010: Fix This Code | Rep 04: Broken dictionary lookup (KeyError traps)
# =============================================================================
# "Calm repairs beat rushed rewrites."
# -----------------------------------------------------------------------------
# Concept: Bug Diagnosis and Repair
# Use Case: Broken dictionary lookup (KeyError traps)
# =============================================================================

# --- Data (do not modify) ---
use_case = 'Broken dictionary lookup (KeyError traps)'
ports = [22, 80, 443, 8004]
index = 0
fixed_count = 0

# --- Your Code (fill in the blanks) ---
for idx in range(len(ports) + ____):
    try:
        print(f"{____}: {ports[____]}")
    except ____:
        ____ += 1
print(f"Errors: {____}")

# --- Expected Output ---
# Broken dictionary lookup (KeyError traps): port 22
# Broken dictionary lookup (KeyError traps): port 80
# Broken dictionary lookup (KeyError traps): port 443
# Broken dictionary lookup (KeyError traps): port 8004
# Errors fixed: 0
