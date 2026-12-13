"""Fail if tracked files contain secrets, credentials, local databases or private paths.

Run before every push:  python scripts/check_no_secrets.py
"""
from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PATTERNS = {
    'private key': re.compile(r'-----BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----'),
    'AWS access key': re.compile(r'AKIA[0-9A-Z]{16}'),
    'GitHub token': re.compile(r'gh[pousr]_[A-Za-z0-9]{36,}'),
    'Slack token': re.compile(r'xox[baprs]-[A-Za-z0-9-]{10,}'),
    'Google API key': re.compile(r'AIza[0-9A-Za-z_\-]{35}'),
    'generic bearer/API secret': re.compile(r'(?i)(?:api[_-]?key|secret|token)\s*[:=]\s*["\'][A-Za-z0-9_\-]{24,}["\']'),
    'M09 demo password': re.compile(r'Demo(?:Pass|Staff|Student\d?)!20\d\d'),
    'M09 shared invitation code': re.compile(r'UNIDEX-DEMO-20\d\d'),
    'database URL with password': re.compile(r'postgres(?:ql)?(?:\+\w+)?://[^:\s/]+:(?!CHANGE_ME|PASSWORD@|ci-only-|\$\{|p@|replace)[^@\s]{6,}@'),
    'Windows user path': re.compile(r'C:\\\\?Users\\\\?[A-Za-z]'),
}
FORBIDDEN_FILES = re.compile(r'(^|/)(\.env|.*\.(db|sqlite3?|db-wal|db-shm|pem|key|p12|pfx|log))$')
ALLOW = {'scripts/check_no_secrets.py'}


def tracked() -> list[str]:
    out = subprocess.run(['git', 'ls-files'], cwd=ROOT, capture_output=True, text=True, check=True).stdout
    return [line for line in out.splitlines() if line]


def main() -> int:
    problems = []
    for rel in tracked():
        if FORBIDDEN_FILES.search(rel) and not rel.endswith('.env.example'):
            problems.append(f'{rel}: file type must not be committed')
            continue
        if rel in ALLOW:
            continue
        path = ROOT / rel
        try:
            text = path.read_text(encoding='utf-8')
        except (UnicodeDecodeError, FileNotFoundError):
            continue
        for name, pattern in PATTERNS.items():
            for m in pattern.finditer(text):
                line = text.count('\n', 0, m.start()) + 1
                problems.append(f'{rel}:{line}: {name}')
    for p in problems:
        print('SECRET-SCAN', p)
    print(f'Secret scan: {len(tracked())} tracked files, {len(problems)} problem(s)')
    return 1 if problems else 0


if __name__ == '__main__':
    sys.exit(main())
