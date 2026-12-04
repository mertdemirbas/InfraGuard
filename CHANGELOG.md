# Changelog

## v0.1.0 - Initial preview

- Linux memory and filesystem capacity checks with configurable thresholds.
- Explicit systemd service checks and optional crm_mon availability probe.
- Terminal and JSON output; documented exit codes.
- Python standard library only; CI on Python 3.10, 3.12 and 3.13.
- The cluster probe does not determine resource health; CPU and Oracle checks are not implemented. Production validation is pending.

MIT licensed. This is an early preview, not a production-ready release. See README.md for usage, requirements and limitations.
