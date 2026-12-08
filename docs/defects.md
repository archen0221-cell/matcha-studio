# Implementation Defects

## Defect 1 — Stale Email Verification Link Remains Valid

**Affected feature:** Account email change and verification (Issue 02)

**Severity:** High — account integrity

### Expected Behavior
When a member requests a new email address, any previously generated, unused verification link for an older pending email address should no longer be valid.

### Actual Behavior
An older verification link remained valid after the member requested verification for a different email address. Using the outdated link could incorrectly replace the member's email address.

### Reproduction
1. Log in to an existing account.
2. Request an email address change.
3. Request another email address change before verifying the first.
4. Attempt to use the original verification link.
5. Observe that the outdated link is accepted instead of rejected.

### Root Cause
Older pending email verification tokens were not invalidated when a new pending email address was requested. Token validation also did not adequately verify that the token's target email matched the member's current pending email.

### Fix
Updated `matcha_studio/auth.py` to invalidate older unused verification tokens and verify that the token's target email matches the current pending email address.

### Verification
- Added regression test: `test_old_pending_email_verification_cannot_replace_latest_pending_email`.
- Confirmed the regression test reproduced the original behavior before the fix.
- Confirmed the test passed after the fix.
- Full Docker test suite passed: 14 tests at the time of the fix.

### Commits
- Baseline: `557cc0330745b82990060bfc7958f09ad612127a`
- Regression test: `92a7d96a53ae59e3383033cdba7b27625a6795e7`
- Fix: `2ddd1da9068de35bda22781f9e34b7a4c5f420f2`
- Documentation: `6e645dd5643471bcfe0e97270699926e1c0bcf9d`

---

## Defect 2 — Authentication Pages Missing Application Styling

**Affected pages:** Login and Registration (Issue 02)

**Severity:** Low — visual consistency

### Expected Behavior
Authentication pages should follow the application's established cream, sage-green, and neutral visual design.

### Actual Behavior
The login and registration pages rendered without the application's stylesheet, resulting in unstyled forms on a white background.

### Reproduction
1. Navigate to `/login` or `/register`.
2. Inspect the page before the fix.
3. Observe that the application stylesheet is not loaded and the pages lack the established visual styling.

### Root Cause
The login and registration templates did not include a link to the existing `style.css` file.

### Fix
Added the existing application stylesheet link to both authentication templates using:

`url_for('static', filename='style.css')`

Updated account-page tests to verify that both responses reference the stylesheet.

### Verification
- Confirmed both new stylesheet assertions failed before the fix.
- Confirmed both assertions passed after the fix.
- Full Docker test suite passed: 43 tests.
- Browser verification confirmed both pages displayed the correct styling.
- Confirmed authentication forms and functionality remained intact.
- No unrelated tracked files were changed.

### Fix Commit
`be1d19ef4b2ead232a1bc374fa087f86c4944169`

### Documentation Commit
To be added after this entry is saved and committed.