# =============================================================================
# CyberBushido Dojo - White Belt
# Kata 006: Sets | Rep 02: Port deduplication
# =============================================================================
# "Clarity begins when duplicates are removed."
# -----------------------------------------------------------------------------
# Concept: Set Operations
# Use Case: Port deduplication
# =============================================================================

# --- Data (do not modify) ---
use_case = 'Port deduplication'
observed_ips = ['10.0.2.10', '10.0.2.11', '10.0.2.11', '10.0.99.99']
threat_feed = {'10.0.99.99', '10.0.42.42'}

# --- Your Code (fill in the blanks) ---
unique_ips = ____(observed_ips)
shared = sorted(unique_ips & ____)
shared_text = ', '.join(shared) if shared else 'none'
print(f"{use_case}: unique={len(____)}")
print(f"Shared threat IPs: {shared_text}")

# --- Expected Output ---
# Port deduplication: unique=3
# Shared threat IPs: 10.0.99.99
