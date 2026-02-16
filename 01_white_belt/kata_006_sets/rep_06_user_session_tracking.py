# =============================================================================
# CyberBushido Dojo - White Belt
# Kata 006: Sets | Rep 06: User session tracking
# =============================================================================
# "Clarity begins when duplicates are removed."
# -----------------------------------------------------------------------------
# Concept: Set Operations
# Use Case: User session tracking
# =============================================================================

# --- Data (do not modify) ---
use_case = 'User session tracking'
observed_ips = ['10.0.6.10', '10.0.6.11', '10.0.6.11', '10.0.99.99']
threat_feed = {'10.0.99.99', '10.0.42.42'}

# --- Your Code ---
# Step 1: Inspect the data and identify the values you need.
# Step 2: Apply Set Operations to this use case.
# Step 3: Build the output in the exact format below.
# Step 4: Keep variable names readable and deterministic.
# YOUR CODE HERE

# --- Expected Output ---
# User session tracking: unique=3
# Shared threat IPs: 10.0.99.99
