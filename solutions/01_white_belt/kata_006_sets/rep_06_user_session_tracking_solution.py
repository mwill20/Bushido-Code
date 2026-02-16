# =============================================================================
# SOLUTION - White Belt | Kata 006: Sets | Rep 06
# =============================================================================

use_case = 'User session tracking'
observed_ips = ['10.0.6.10', '10.0.6.11', '10.0.6.11', '10.0.99.99']
threat_feed = {'10.0.99.99', '10.0.42.42'}

unique_ips = set(observed_ips)
shared = sorted(unique_ips & threat_feed)
shared_text = ', '.join(shared) if shared else 'none'
print(f"{use_case}: unique={len(unique_ips)}")
print(f"Shared threat IPs: {shared_text}")
