# Verified defects

## DEF-01: Superseded email verification link could change the account email

- **Affected behavior:** A Member can request a change from the currently verified email to a pending address, then request a second change before verifying the first. Previously, the first link remained valid and could activate the older address.
- **Regression test:** `test_old_pending_email_verification_cannot_replace_latest_pending_email` in [`tests/test_accounts.py`](../tests/test_accounts.py).
- **Original failure evidence:** The earlier failing run is recorded in the Copilot conversation. Its output showed the stale link returned HTTP 302 where the test expected HTTP 400. The original raw output was not saved as a standalone file.
- **Fresh reproduction:** After commit `92a7d96`, the regression test was run against the vulnerable implementation and failed with `AssertionError: assert 302 == 400`. The fresh run is distinct from the original failure; its captured output is at `C:\Users\arche\.copilot\session-state\8f3bc3e2-3e22-4ec6-b2e0-0a17772e9091\files\issue02-recovery-20261207-183838\fresh-regression-red-run.txt`.
- **Resolution:** New email-change requests invalidate earlier unused email-verification tokens. Verification also rejects a token if its target no longer matches the Member's current pending email.
- **Commit evidence:** The Issue 02 baseline is `557cc0330745b82990060bfc7958f09ad612127a`; regression test addition is `92a7d96a53ae59e3383033cdba7b27625a6795e7`; fix is `2ddd1da9068de35bda22781f9e34b7a4c5f420f2`.
- **Verification:** The regression test passed after the fix, and the full Docker suite passed: 14 tests.
