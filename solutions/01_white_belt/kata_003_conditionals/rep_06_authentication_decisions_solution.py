# =============================================================================
# SOLUTION - White Belt | Kata 003: Conditionals | Rep 06
# =============================================================================

use_case = 'Authentication decisions'
severity = 'high'

if severity == 'high':
    action = 'ESCALATE'
elif severity == 'medium':
    action = 'INVESTIGATE'
else:
    action = 'MONITOR'
print(f"{use_case}: {action}")
