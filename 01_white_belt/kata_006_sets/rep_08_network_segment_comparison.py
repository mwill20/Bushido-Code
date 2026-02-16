# =============================================================================
# CyberBushido Dojo - White Belt
# Kata 006: Sets | Rep 08: Network segment comparison
# =============================================================================
# "Clarity begins when duplicates are removed."
# -----------------------------------------------------------------------------
# Concept: Set Operations
# Use Case: Network segment comparison
# =============================================================================

# --- Data (do not modify) ---
use_case = 'Network segment comparison'
observed_ips = ['10.0.8.10', '10.0.8.11', '10.0.8.11', '10.0.99.99']
threat_feed = {'10.0.99.99', '10.0.42.42'}

# --- Your Code ---
# Use the provided data and apply Set Operations.
# Print output that exactly matches the expected block.
# YOUR CODE HERE

# --- Expected Output ---
# Network segment comparison: unique=3
# Shared threat IPs: 10.0.99.99
