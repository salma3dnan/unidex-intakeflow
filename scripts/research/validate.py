"""Validate data/research: python scripts/research/validate.py  (exit 1 on any error)."""
import sys
from research_lib import validate_all

records, errors = validate_all()
for e in errors:
    print('ERROR', e)
print(f'{len(records)} institution records, {len(errors)} error(s)')
sys.exit(1 if errors else 0)
