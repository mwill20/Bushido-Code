# =============================================================================
# CyberBushido Dojo - White Belt
# Kata 003: Conditionals | Rep 01: Alert severity classification
# =============================================================================
# "Read the terrain before you choose a path."
# -----------------------------------------------------------------------------
# Concept: Conditional Logic (if/elif/else)
# Use Case: Alert severity classification
# =============================================================================

# --- Data (do not modify) ---
use_case = 'Alert severity classification'
severity = 'low'

# --- Your Code (fill in the blanks) ---
if severity == ____:
    action = 'ESCALATE'
elif severity == ____:
    action = 'INVESTIGATE'
else:
    action = ____
print(f"{use_case}: {action}")

# --- Expected Output ---
# Alert severity classification: MONITOR
