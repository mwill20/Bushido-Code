# =============================================================================
# CyberBushido Dojo - White Belt
# Kata 005: Dictionaries | Rep 04: Header key-value parsing
# =============================================================================
# "Name each detail and the map becomes clear."
# -----------------------------------------------------------------------------
# Concept: Dictionary Operations
# Use Case: Header key-value parsing
# =============================================================================

# --- Data (do not modify) ---
use_case = 'Header key-value parsing'
target_port = 3306
service_map = {22: 'ssh', 80: 'http', 443: 'https', 3306: 'mysql', 8080: 'http-alt'}

# --- Your Code (fill in the blanks) ---
if ____ in ____:
    service = ____[____]
else:
    service = ____
print(f"{____}: {service}")

# --- Expected Output ---
# Header key-value parsing: 3306->mysql
# Known services: 5
