# =============================================================================
# CyberBushido Dojo - White Belt
# Kata 010: Fix This Code | Rep 05: Broken loop (infinite loop)
# =============================================================================
# "Calm repairs beat rushed rewrites."
# -----------------------------------------------------------------------------
# Concept: Bug Diagnosis and Repair
# Use Case: Broken loop (infinite loop)
# =============================================================================

# --- Data (do not modify) ---
use_case = 'Broken loop (infinite loop)'
ports = [22, 80, 443, 8005]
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
# Broken loop (infinite loop): port 22
# Broken loop (infinite loop): port 80
# Broken loop (infinite loop): port 443
# Broken loop (infinite loop): port 8005
# Errors fixed: 0
