# =============================================================================
# CyberBushido Dojo - White Belt
# Kata 005: Dictionaries | Rep 01: IP-to-hostname maps
# =============================================================================
# "Name each detail and the map becomes clear."
# -----------------------------------------------------------------------------
# Concept: Dictionary Operations
# Use Case: IP-to-hostname maps
# =============================================================================

# --- Data (do not modify) ---
use_case = 'IP-to-hostname maps'
target_port = 22
service_map = {22: 'ssh', 80: 'http', 443: 'https', 3306: 'mysql', 8080: 'http-alt'}

# --- Your Code (fill in the blanks) ---
service = service_map.get(____, 'unknown')
print(f"{use_case}: {target_port}->{____}")
print(f"Known services: {____(service_map)}")

# --- Expected Output ---
# IP-to-hostname maps: 22->ssh
# Known services: 5
