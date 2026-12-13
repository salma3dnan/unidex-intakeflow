"""CLI: python scripts/export_powerbi.py --output ./exports/demo_20261120 --as-of 2026-11-20T12:00:00Z

Read-only source DB; outputs de-identified synthetic analytical CSVs.
"""
import argparse
from datetime import datetime
import json
import os
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT / 'backend'))
from intakeflow.bi_export import generate_exports
from intakeflow.db import make_session_factory


def main():
    parser=argparse.ArgumentParser(description='Synthetic-only IntakeFlow Power BI exports')
    parser.add_argument('--database-url', default=os.getenv('DATABASE_URL') or f'sqlite:///{ROOT / "backend" / "intakeflow_demo.db"}')
    parser.add_argument('--output',required=True,type=Path)
    parser.add_argument('--as-of',required=True,help='Explicit UTC timestamp ending in Z, e.g. 2026-11-20T12:00:00Z')
    args=parser.parse_args()
    try:
        when=datetime.fromisoformat(args.as_of.replace('Z','+00:00'))
        engine,Session=make_session_factory(args.database_url)
        with Session() as session:
            result=generate_exports(session,args.output.resolve(),when)
        print(json.dumps(result,indent=2))
    except Exception as exc:
        parser.exit(1, f'Export refused: {type(exc).__name__}: {exc}\n')
    finally:
        if 'engine' in locals():
            engine.dispose()


if __name__ == '__main__':
    main()
