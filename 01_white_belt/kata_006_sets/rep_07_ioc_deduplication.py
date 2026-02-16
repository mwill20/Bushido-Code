# =============================================================================
# CyberBushido Dojo - White Belt
# Kata 006: Sets | Rep 07: IOC deduplication
# =============================================================================
# "Clarity begins when duplicates are removed."
# -----------------------------------------------------------------------------
# Concept: Set Operations
# Use Case: IOC deduplication
# =============================================================================

# --- Data (do not modify) ---
use_case = 'IOC deduplication'
observed_ips = ['10.0.7.10', '10.0.7.11', '10.0.7.11', '10.0.99.99']
threat_feed = {'10.0.99.99', '10.0.42.42'}

# --- Your Code ---
# Step 1: Inspect the data and identify the values you need.
# Step 2: Apply Set Operations to this use case.
# Step 3: Build the output in the exact format below.
# Step 4: Keep variable names readable and deterministic.
# YOUR CODE HERE

# --- Expected Output ---
# IOC deduplication: unique=3
# Shared threat IPs: 10.0.99.99
