"""Validate data/research: python scripts/research/validate.py  (exit 1 on any error)."""
import sys
from research_lib import validate_all, validate_programmes

records, errors = validate_all()
prog_count, prog_errors = validate_programmes({r['id'] for r in records})
errors += prog_errors
for e in errors:
    print('ERROR', e)
print(f'{len(records)} institution records, {prog_count} programme records, {len(errors)} error(s)')
sys.exit(1 if errors else 0)
