# =============================================================================
# CyberBushido Dojo - White Belt
# Kata 006: Sets | Rep 04: Blocklist unions
# =============================================================================
# "Clarity begins when duplicates are removed."
# -----------------------------------------------------------------------------
# Concept: Set Operations
# Use Case: Blocklist unions
# =============================================================================

# --- Data (do not modify) ---
use_case = 'Blocklist unions'
observed_ips = ['10.0.4.10', '10.0.4.11', '10.0.4.11', '10.0.99.99']
threat_feed = {'10.0.99.99', '10.0.42.42'}

# --- Your Code (fill in the blanks) ---
unique_items = ____(scan_ports)
missing = required_ports - ____
count = len(____)
print(f"{____}: {sorted(____)}")
print(f"Missing: {count}")

# --- Expected Output ---
# Blocklist unions: unique=3
# Shared threat IPs: 10.0.99.99
