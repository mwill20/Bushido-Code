# =============================================================================
# CyberBushido Dojo - White Belt
# Kata 003: Conditionals | Rep 03: Protocol identification
# =============================================================================
# "Read the terrain before you choose a path."
# -----------------------------------------------------------------------------
# Concept: Conditional Logic (if/elif/else)
# Use Case: Protocol identification
# =============================================================================

# --- Data (do not modify) ---
use_case = 'Protocol identification'
severity = 'high'

# --- Your Code (fill in the blanks) ---
if severity == ____:
    action = 'ESCALATE'
elif severity == ____:
    action = 'INVESTIGATE'
else:
    action = ____
print(f"{use_case}: {action}")

# --- Expected Output ---
# Protocol identification: ESCALATE
