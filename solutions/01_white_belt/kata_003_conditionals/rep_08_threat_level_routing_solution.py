# =============================================================================
# SOLUTION - White Belt | Kata 003: Conditionals | Rep 08
# =============================================================================

use_case = 'Threat level routing'
severity = 'medium'

if severity == 'high':
    action = 'ESCALATE'
elif severity == 'medium':
    action = 'INVESTIGATE'
else:
    action = 'MONITOR'
print(f"{use_case}: {action}")
