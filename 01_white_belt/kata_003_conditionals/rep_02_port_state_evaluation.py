# =============================================================================
# CyberBushido Dojo - White Belt
# Kata 003: Conditionals | Rep 02: Port state evaluation
# =============================================================================
# "Read the terrain before you choose a path."
# -----------------------------------------------------------------------------
# Concept: Conditional Logic (if/elif/else)
# Use Case: Port state evaluation
# =============================================================================

# --- Data (do not modify) ---
use_case = 'Port state evaluation'
severity = 'medium'

# --- Your Code (fill in the blanks) ---
if severity == ____:
    action = 'ESCALATE'
elif severity == ____:
    action = 'INVESTIGATE'
else:
    action = ____
print(f"{use_case}: {action}")

# --- Expected Output ---
# Port state evaluation: INVESTIGATE
