# =============================================================================
# SOLUTION - White Belt | Kata 003: Conditionals | Rep 10
# =============================================================================

use_case = 'Certificate validation'
severity = 'low'

if severity == 'high':
    action = 'ESCALATE'
elif severity == 'medium':
    action = 'INVESTIGATE'
else:
    action = 'MONITOR'
print(f"{use_case}: {action}")
