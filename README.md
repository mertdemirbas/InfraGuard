# InfraGuard

[![Tests](https://github.com/mertdemirbas/InfraGuard/actions/workflows/tests.yml/badge.svg)](https://github.com/mertdemirbas/InfraGuard/actions/workflows/tests.yml)

A lightweight, read-only Linux infrastructure health checker for system administrators and small operations teams. It runs on demand, needs no agent, and uses only the Python standard library. Early-stage project; production validation and external adoption have not yet been established.

## Quick start

Requires Linux and Python 3.7 or newer (use a supported Python version in production). No root privileges are normally needed for memory and filesystem checks. Service checks require systemd; cluster probes require Pacemaker tools and appropriate access.

```sh
python3 infraguard.py
python3 infraguard.py --path / --path /var --service nginx --json
python3 infraguard.py --warn 75 --critical 90
python3 -m unittest discover -s tests -v
```

## Current scope

- Memory pressure approximation based on `/proc/meminfo` and `MemAvailable`.
- Filesystem capacity checks for selected paths.
- Active-state checks for explicitly selected systemd services (not application readiness).
- Optional `crm_mon` connectivity/availability probe (`--cluster`); always reports UNKNOWN because resource health is not yet parsed.
- Human-readable and JSON reports with configurable thresholds.
- Read-only operation: no restarts, remediation, network transmission or credential collection.

Exit codes: `0` OK, `1` WARNING, `2` CRITICAL, `3` UNKNOWN. Priority when multiple results occur: CRITICAL > UNKNOWN > WARNING > OK. Argument errors use argparse's exit code 2. Review JSON check results for details.

## Roadmap

CPU sampling, certificate expiry, HTML reports, Oracle listener and database checks, structured Pacemaker resource health, optional notifications and deployment packaging. These are planned, not implemented. Test on non-production systems before using for operational alerting.

## Contributing

Issues and pull requests are welcome. Include a reproducible example, expected behavior and tests. Redact hostnames, credentials and production details. Do not submit proprietary code or confidential data.

## License

MIT; see [LICENSE](LICENSE).

## Related projects

- [ClusterWatch](https://github.com/mertdemirbas/ClusterWatch) — Pacemaker XML snapshot analysis.
- [LogPilot](https://github.com/mertdemirbas/LogPilot) — Local log and Oracle error-code summaries.

These are independent early-stage projects; the links do not imply implemented integrations.
