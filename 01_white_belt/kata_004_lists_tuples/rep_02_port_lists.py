# =============================================================================
# CyberBushido Dojo - White Belt
# Kata 004: Lists & Tuples | Rep 02: Port lists
# =============================================================================
# "Order reveals patterns that chaos hides."
# -----------------------------------------------------------------------------
# Concept: List and Tuple Operations
# Use Case: Port lists
# =============================================================================

# --- Data (do not modify) ---
use_case = 'Port lists'
ports = [22, 80, 443]
extra_ports = (8002, 8102)

# --- Your Code (fill in the blanks) ---
ports.extend(____)
first = ports[0]
total = len(ports)
print(f"{use_case}: first={____}")
print(f"Total ports: {____}")
print(f"Last port: {ports[____]}")

# --- Expected Output ---
# Port lists: first=22
# Total ports: 5
# Last port: 8102
