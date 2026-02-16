# =============================================================================
# CyberBushido Dojo - White Belt
# Kata 005: Dictionaries | Rep 07: Alert metadata
# =============================================================================
# "Name each detail and the map becomes clear."
# -----------------------------------------------------------------------------
# Concept: Dictionary Operations
# Use Case: Alert metadata
# =============================================================================

# --- Data (do not modify) ---
use_case = 'Alert metadata'
target_port = 80
service_map = {22: 'ssh', 80: 'http', 443: 'https', 3306: 'mysql', 8080: 'http-alt'}

# --- Your Code ---
# Step 1: Inspect the data and identify the values you need.
# Step 2: Apply Dictionary Operations to this use case.
# Step 3: Build the output in the exact format below.
# Step 4: Keep variable names readable and deterministic.
# YOUR CODE HERE

# --- Expected Output ---
# Alert metadata: 80->http
# Known services: 5
