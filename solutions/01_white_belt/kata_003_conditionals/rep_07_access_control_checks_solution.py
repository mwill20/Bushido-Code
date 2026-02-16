# =============================================================================
# SOLUTION - White Belt | Kata 003: Conditionals | Rep 07
# =============================================================================

use_case = 'Access control checks'
severity = 'low'

if severity == 'high':
    action = 'ESCALATE'
elif severity == 'medium':
    action = 'INVESTIGATE'
else:
    action = 'MONITOR'
print(f"{use_case}: {action}")
