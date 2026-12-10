# LSEG Workspace connection-only check - r01

Author: Jimmy, assisted by local Codex. Date: 27 October 2026. Status: connected locally; unpublished. No market-selection, model or group decision.

The user requested connecting to the already-open Workspace desktop application. Agent 1's existing [LSEG adapter](../../src/agent1/providers/lseg.py) was inspected and its session-opening policy followed. the Agent 1 teammate's earlier acquisition evidence remains independent: success here does not overturn the earlier `.SPX` data-entitlement denial.

## Method and result

Workspace process was present. The research environment lacked the optional SDK, so a separate ignored environment was created at `.tmp/lseg-connection-env`, installing the repository-pinned `lseg-data==2.1.1`. The initial install was unusually slow. After verifying the exact installer child process, it was stopped and the same install completed with `--no-compile`; dependencies were reported installed. The Agent 2 environment and all datasets were unchanged by this installation.

A single `desktop.workspace` session-opening attempt used the saved user `LSEG_APP_KEY` through the process environment. Console/file SDK logging was disabled and raw SDK messages were withheld. No credential value, account identity or credential-bearing URL was displayed or recorded. The diagnostic had a 60-second watchdog.

Observed result at 2026-10-27 14:31:22 UTC: **connected**. SDK 2.1.1 returned an Opened desktop API session; the Python session was then closed successfully. Workspace itself was not logged out. No market-data call was made, so instrument, field and history entitlements remain untested. No validation/test or Model 2 data were accessed.

Local evidence: `data/agent1-diagnostics/jimmy/2026-10-27-lseg-connection-r01/connection.json`. Local diagnostic source: `.tmp/jimmy_lseg_connection_20261027_r01.py`. To reproduce, supply the saved user key privately to the process environment, run the diagnostic with the isolated Python, and use a new evidence directory/ID. Never paste keys into a command literal, tracked file or chat. SDK debug logs must remain disabled.

Next action, if requested: define an explicit permitted instrument/field/date range for a separate Agent 1 acquisition check. A working session is not evidence of data entitlement or point-in-time validity. This diagnostic and the new training-only research notes remain local; publication requires approval.
