# =============================================================================
# SOLUTION - White Belt | Kata 006: Sets | Rep 10
# =============================================================================

use_case = 'Tag normalization'
observed_ips = ['10.0.10.10', '10.0.10.11', '10.0.10.11', '10.0.99.99']
threat_feed = {'10.0.99.99', '10.0.42.42'}

unique_ips = set(observed_ips)
shared = sorted(unique_ips & threat_feed)
shared_text = ', '.join(shared) if shared else 'none'
print(f"{use_case}: unique={len(unique_ips)}")
print(f"Shared threat IPs: {shared_text}")
