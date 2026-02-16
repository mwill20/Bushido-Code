# =============================================================================
# SOLUTION - White Belt | Kata 003: Conditionals | Rep 09
# =============================================================================

use_case = 'Firewall rule matching'
severity = 'high'

if severity == 'high':
    action = 'ESCALATE'
elif severity == 'medium':
    action = 'INVESTIGATE'
else:
    action = 'MONITOR'
print(f"{use_case}: {action}")
