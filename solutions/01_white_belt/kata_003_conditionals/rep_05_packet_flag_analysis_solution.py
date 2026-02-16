# =============================================================================
# SOLUTION - White Belt | Kata 003: Conditionals | Rep 05
# =============================================================================

use_case = 'Packet flag analysis'
severity = 'medium'

if severity == 'high':
    action = 'ESCALATE'
elif severity == 'medium':
    action = 'INVESTIGATE'
else:
    action = 'MONITOR'
print(f"{use_case}: {action}")
