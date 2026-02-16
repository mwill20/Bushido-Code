# =============================================================================
# CyberBushido Dojo - White Belt
# Kata 005: Dictionaries | Rep 02: Port-service lookups
# =============================================================================
# "Name each detail and the map becomes clear."
# -----------------------------------------------------------------------------
# Concept: Dictionary Operations
# Use Case: Port-service lookups
# =============================================================================

# --- Data (do not modify) ---
use_case = 'Port-service lookups'
target_port = 80
service_map = {22: 'ssh', 80: 'http', 443: 'https', 3306: 'mysql', 8080: 'http-alt'}

# --- Your Code (fill in the blanks) ---
service = service_map.get(____, 'unknown')
print(f"{use_case}: {target_port}->{____}")
print(f"Known services: {____(service_map)}")

# --- Expected Output ---
# Port-service lookups: 80->http
# Known services: 5
