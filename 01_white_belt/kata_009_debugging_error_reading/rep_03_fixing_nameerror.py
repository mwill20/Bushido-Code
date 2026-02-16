# =============================================================================
# CyberBushido Dojo - White Belt
# Kata 009: Debugging & Error Reading | Rep 03: Fixing NameError
# =============================================================================
# "Read the failure clearly, then cut once."
# -----------------------------------------------------------------------------
# Concept: Traceback Analysis
# Use Case: Fixing NameError
# =============================================================================

# --- Data (do not modify) ---
use_case = 'Fixing NameError'
raw_value = '43'
offset = 3

# --- Your Code (fill in the blanks) ---
try:
    parsed = ____(raw_value)
    result = parsed + ____
    print(f"{use_case}: {____}")
except ValueError as err:
    print(f"{use_case}: ERROR {err}")

# --- Expected Output ---
# Fixing NameError: 46
