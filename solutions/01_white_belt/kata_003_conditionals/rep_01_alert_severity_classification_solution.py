# =============================================================================
# SOLUTION - White Belt | Kata 003: Conditionals | Rep 01
# =============================================================================

use_case = 'Alert severity classification'
severity = 'low'

if severity == 'high':
    action = 'ESCALATE'
elif severity == 'medium':
    action = 'INVESTIGATE'
else:
    action = 'MONITOR'
print(f"{use_case}: {action}")
