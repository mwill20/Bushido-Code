# =============================================================================
# CyberBushido Dojo - White Belt
# Kata 005: Dictionaries | Rep 08: Routing tables
# =============================================================================
# "Name each detail and the map becomes clear."
# -----------------------------------------------------------------------------
# Concept: Dictionary Operations
# Use Case: Routing tables
# =============================================================================

# --- Data (do not modify) ---
use_case = 'Routing tables'
target_port = 443
service_map = {22: 'ssh', 80: 'http', 443: 'https', 3306: 'mysql', 8080: 'http-alt'}

# --- Your Code ---
# Use the provided data and apply Dictionary Operations.
# Print output that exactly matches the expected block.
# YOUR CODE HERE

# --- Expected Output ---
# Routing tables: 443->https
# Known services: 5
