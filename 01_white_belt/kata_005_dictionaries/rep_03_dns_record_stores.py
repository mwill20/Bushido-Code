# =============================================================================
# CyberBushido Dojo - White Belt
# Kata 005: Dictionaries | Rep 03: DNS record stores
# =============================================================================
# "Name each detail and the map becomes clear."
# -----------------------------------------------------------------------------
# Concept: Dictionary Operations
# Use Case: DNS record stores
# =============================================================================

# --- Data (do not modify) ---
use_case = 'DNS record stores'
target_port = 443
service_map = {22: 'ssh', 80: 'http', 443: 'https', 3306: 'mysql', 8080: 'http-alt'}

# --- Your Code (fill in the blanks) ---
service = service_map.get(____, 'unknown')
print(f"{use_case}: {target_port}->{____}")
print(f"Known services: {____(service_map)}")

# --- Expected Output ---
# DNS record stores: 443->https
# Known services: 5
