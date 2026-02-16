# =============================================================================
# CyberBushido Dojo - White Belt
# Kata 006: Sets | Rep 05: Protocol sets
# =============================================================================
# "Clarity begins when duplicates are removed."
# -----------------------------------------------------------------------------
# Concept: Set Operations
# Use Case: Protocol sets
# =============================================================================

# --- Data (do not modify) ---
use_case = 'Protocol sets'
observed_ips = ['10.0.5.10', '10.0.5.11', '10.0.5.11', '10.0.99.99']
threat_feed = {'10.0.99.99', '10.0.42.42'}

# --- Your Code (fill in the blanks) ---
unique_items = ____(scan_ports)
missing = required_ports - ____
count = len(____)
print(f"{____}: {sorted(____)}")
print(f"Missing: {count}")

# --- Expected Output ---
# Protocol sets: unique=3
# Shared threat IPs: 10.0.99.99
