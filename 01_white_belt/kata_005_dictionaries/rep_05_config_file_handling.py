# =============================================================================
# CyberBushido Dojo - White Belt
# Kata 005: Dictionaries | Rep 05: Config file handling
# =============================================================================
# "Name each detail and the map becomes clear."
# -----------------------------------------------------------------------------
# Concept: Dictionary Operations
# Use Case: Config file handling
# =============================================================================

# --- Data (do not modify) ---
use_case = 'Config file handling'
target_port = 8080
service_map = {22: 'ssh', 80: 'http', 443: 'https', 3306: 'mysql', 8080: 'http-alt'}

# --- Your Code (fill in the blanks) ---
if ____ in ____:
    service = ____[____]
else:
    service = ____
print(f"{____}: {service}")

# --- Expected Output ---
# Config file handling: 8080->http-alt
# Known services: 5
