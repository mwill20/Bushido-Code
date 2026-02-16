# =============================================================================
# SOLUTION - White Belt | Kata 003: Conditionals | Rep 02
# =============================================================================

use_case = 'Port state evaluation'
severity = 'medium'

if severity == 'high':
    action = 'ESCALATE'
elif severity == 'medium':
    action = 'INVESTIGATE'
else:
    action = 'MONITOR'
print(f"{use_case}: {action}")
