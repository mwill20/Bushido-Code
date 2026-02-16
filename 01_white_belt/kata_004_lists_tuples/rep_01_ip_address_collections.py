# =============================================================================
# CyberBushido Dojo - White Belt
# Kata 004: Lists & Tuples | Rep 01: IP address collections
# =============================================================================
# "Order reveals patterns that chaos hides."
# -----------------------------------------------------------------------------
# Concept: List and Tuple Operations
# Use Case: IP address collections
# =============================================================================

# --- Data (do not modify) ---
use_case = 'IP address collections'
ports = [22, 80, 443]
extra_ports = (8001, 8101)

# --- Your Code (fill in the blanks) ---
ports.extend(____)
first = ports[0]
total = len(ports)
print(f"{use_case}: first={____}")
print(f"Total ports: {____}")
print(f"Last port: {ports[____]}")

# --- Expected Output ---
# IP address collections: first=22
# Total ports: 5
# Last port: 8101
