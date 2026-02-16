# =============================================================================
# CyberBushido Dojo - White Belt
# Kata 006: Sets | Rep 09: Permission overlap
# =============================================================================
# "Clarity begins when duplicates are removed."
# -----------------------------------------------------------------------------
# Concept: Set Operations
# Use Case: Permission overlap
# =============================================================================

# --- Data (do not modify) ---
use_case = 'Permission overlap'
observed_ips = ['10.0.9.10', '10.0.9.11', '10.0.9.11', '10.0.99.99']
threat_feed = {'10.0.99.99', '10.0.42.42'}

# --- Your Code ---
# Use the provided data and apply Set Operations.
# Print output that exactly matches the expected block.
# YOUR CODE HERE

# --- Expected Output ---
# Permission overlap: unique=3
# Shared threat IPs: 10.0.99.99
