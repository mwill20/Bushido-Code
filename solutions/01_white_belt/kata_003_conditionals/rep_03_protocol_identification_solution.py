# =============================================================================
# SOLUTION - White Belt | Kata 003: Conditionals | Rep 03
# =============================================================================

use_case = 'Protocol identification'
severity = 'high'

if severity == 'high':
    action = 'ESCALATE'
elif severity == 'medium':
    action = 'INVESTIGATE'
else:
    action = 'MONITOR'
print(f"{use_case}: {action}")
