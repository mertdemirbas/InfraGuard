#!/usr/bin/env python3
"""Read-only Linux health checks. No third-party packages required."""
import argparse
import datetime as dt
import json
import shutil
import subprocess
import sys
from pathlib import Path


def result(name, status, detail):
    return dict(check=name, status=status, detail=detail)


def usage(name, percent, warn, critical):
    status = 'CRITICAL' if percent >= critical else 'WARNING' if percent >= warn else 'OK'
    return result(name, status, f'{percent:.1f}% used')


def memory():
    values = {}
    for line in Path('/proc/meminfo').read_text().splitlines():
        key, value = line.split(':', 1)
        values[key] = int(value.split()[0])
    return 100 * (1 - values['MemAvailable'] / values['MemTotal'])


def command(name, args, interpret):
    if not shutil.which(args[0]):
        return result(name, 'UNKNOWN', f'{args[0]} not installed')
    try:
        p = subprocess.run(args, capture_output=True, text=True, timeout=10, check=False)
        return interpret(p)
    except (OSError, subprocess.TimeoutExpired) as exc:
        return result(name, 'UNKNOWN', str(exc))


def service(unit):
    def interpret(p):
        state = p.stdout.strip()
        if p.returncode == 0 and state == 'active':
            return result(f'service:{unit}', 'OK', state)
        if state in ('inactive', 'failed', 'deactivating'):
            return result(f'service:{unit}', 'CRITICAL', state)
        return result(f'service:{unit}', 'UNKNOWN', state or 'systemctl unavailable or inaccessible')
    return command(f'service:{unit}', ['systemctl', 'is-active', '--', unit], interpret)


def cluster():
    # crm_mon returns its own health-oriented exit status in one-shot mode.
    # Do not claim cluster health from a successful command alone.
    def interpret(p):
        return result('cluster', 'UNKNOWN', f'crm_mon exit={p.returncode}; inspect crm_mon -1 for resource health')
    return command('cluster', ['crm_mon', '-1'], interpret)


def guarded(name, fn):
    try:
        return fn()
    except (OSError, ValueError, KeyError, ZeroDivisionError) as exc:
        return result(name, 'UNKNOWN', str(exc))


def exit_code(checks):
    statuses = {c['status'] for c in checks}
    for status, code in [('CRITICAL', 2), ('UNKNOWN', 3), ('WARNING', 1)]:
        if status in statuses:
            return code
    return 0


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--path', action='append', default=[], help='Filesystem path to inspect; repeatable (default /)')
    p.add_argument('--service', action='append', default=[], help='Expected-active systemd unit; repeatable')
    p.add_argument('--cluster', action='store_true', help='Probe crm_mon availability (not a cluster health verdict)')
    p.add_argument('--warn', type=float, default=80)
    p.add_argument('--critical', type=float, default=90)
    p.add_argument('--json', action='store_true', help='Output JSON instead of text')
    a = p.parse_args(argv)
    if not 0 <= a.warn < a.critical <= 100:
        p.error('require 0 <= warn < critical <= 100')
    if not sys.platform.startswith('linux'):
        p.error('Linux is required')
    checks = [guarded('memory', lambda: usage('memory', memory(), a.warn, a.critical))]
    for path in a.path or ['/']:
        def disk():
            d = shutil.disk_usage(path)
            return usage(f'disk:{path}', 100 * d.used / d.total, a.warn, a.critical)
        checks.append(guarded(f'disk:{path}', disk))
    checks.extend(service(unit) for unit in a.service)
    if a.cluster:
        checks.append(cluster())
    if a.json:
        print(json.dumps({'timestamp': dt.datetime.now(dt.timezone.utc).isoformat(), 'checks': checks}, indent=2))
    else:
        for c in checks:
            print(f"{c['status']:8} {c['check']}: {c['detail']}")
    return exit_code(checks)


if __name__ == '__main__':
    sys.exit(main())
