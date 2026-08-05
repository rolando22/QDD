#!/usr/bin/env python3
"""Portable entrypoint for SABRE discovery, catalog, and triage."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path


SCRIPTS_DIR = Path(__file__).resolve().parent


def run_script(script_name: str, passthrough: list[str]) -> int:
    return subprocess.call([sys.executable, str(SCRIPTS_DIR / script_name), *passthrough])


def main() -> int:
    if len(sys.argv) < 2 or sys.argv[1] in {'-h', '--help', 'help'}:
        print('Usage: sabre_agent.py {discover|catalog|triage} [args...]', file=sys.stderr)
        print('  sabre_agent.py discover --workspace <workspace> [--remote --gitlab-group <group>]', file=sys.stderr)
        print('  sabre_agent.py catalog --workspace <workspace> [--repo-index <path> --catalog <path>]', file=sys.stderr)
        print("  sabre_agent.py triage --workspace <workspace> --service send-receipt-ms --log-text 'InvalidSecurityToken'", file=sys.stderr)
        return 0 if len(sys.argv) >= 2 else 2

    commands = {
        'discover': 'sabre_discovery.py',
        'catalog': 'sabre_catalog_builder.py',
        'triage': 'sabre_triage_agent.py',
    }
    command = sys.argv[1]
    if command not in commands:
        print(f'Unknown command: {command}', file=sys.stderr)
        return 2
    return run_script(commands[command], sys.argv[2:])


if __name__ == '__main__':
    raise SystemExit(main())
