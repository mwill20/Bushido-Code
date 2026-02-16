# =============================================================================
# SOLUTION - White Belt | Kata 003: Conditionals | Rep 04
# =============================================================================

use_case = 'IP allowlist/blocklist checks'
severity = 'low'

if severity == 'high':
    action = 'ESCALATE'
elif severity == 'medium':
    action = 'INVESTIGATE'
else:
    action = 'MONITOR'
print(f"{use_case}: {action}")
