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
d114e0c

---

## Defect 03 — Private Recipe Variations Require a Name

### Requirement Violated
Issue 08 explicitly allows members to create private recipe variations with optional names. A variation should be saved even when the member leaves the name field blank.

### Original Behavior
The variation creation form required a name, the model disallowed `NULL` values, and the creation route rejected empty names. Submitting the form without a name returned HTTP 400 instead of creating the variation.

### Reproduction
1. Log in as a member.
2. Open a curated recipe.
3. Select the option to create a private variation.
4. Leave the variation name blank and submit the form.
5. Observe that the application returns HTTP 400 rather than saving the variation.

### Root Cause
The implementation treated variation names as mandatory in multiple places:
- The variation model defined the name field as non-nullable.
- The creation route rejected empty or missing names.
- The creation form marked the name field as required.

### Fix Implemented
Updated the variation model and creation validation to allow missing or whitespace-only names, storing them as `NULL`. The form no longer requires a name.

Unnamed variations display **"Untitled variation"** in the variations list and detail page. The original source recipe title remains stored separately and is not overwritten by the fallback label.

A database migration was added to make the variation name column nullable. The migration downgrade assigns a fallback label to unnamed variations before restoring the non-null constraint.

### Regression Test
Added a regression test that verifies a member can create a variation without entering a name and access the saved variation afterward. Existing named-variation coverage was preserved.

Added migration coverage verifying that the variation name column allows `NULL`.

### Verification
- Regression test failed before the fix because the application returned HTTP 400 instead of HTTP 302.
- Docker migration applied successfully.
- Focused variation and migration tests: **6 passed**.
- Full Docker test suite: **48 passed**.
- `git diff --check` passed.
- Final implementation diff reviewed.

### Fix Commits
- `985c214` — Allow optional names for private variations
- `a5665ee` — Add migration for optional variation names

### Documentation Commit
e179fa0

---

## Defect 04 — Private Variations Cannot Add, Remove, or Swap Ingredients

### Requirement Violated
Issue 08 requires members to customize ingredients in private recipe variations, including adding, removing, swapping, and adjusting ingredient lines (PRD Story 54).

### Original Behavior
The private variation edit form supported quantity changes only. Ingredient names and units appeared as static text, and the update route required the submitted quantity count to match the existing number of ingredient rows.

As a result:
- Adding an ingredient caused HTTP 400.
- Removing an ingredient caused HTTP 400.
- Submitting replacement ingredient names and units returned HTTP 302, but the changes were ignored.
- Editing existing quantities worked correctly.

### Reproduction
1. Log in as a member.
2. Open an existing private recipe variation.
3. Attempt to add an ingredient line and submit.
4. Observe HTTP 400.
5. Attempt to remove an ingredient line and submit.
6. Observe HTTP 400.
7. Attempt to replace an ingredient name and unit.
8. Observe that the application redirects successfully but retains the original ingredient name and unit.

### Root Cause
The variation update route accepted quantity values only and required the number of submitted quantities to equal the number of existing ingredient rows. The detail template rendered ingredient names and units as static text, preventing members from editing them.

### Fix Implemented
Extended the private variation editing functionality to support:
- Adding new ingredient lines.
- Removing existing ingredient lines.
- Swapping ingredients by editing their names and units.
- Updating ingredient quantities.

Added client-side form controls in `variation_form.js` and updated the variation detail template and styling.

Server-side validation rejects empty or invalid submissions without changing saved ingredients. Updates remain scoped to the authenticated owner's selected variation and do not modify the original public recipe or other variations.

No database migration was required because the existing variation-ingredient relationship already supported separate ingredient rows.

### Regression Tests
Added regression coverage in `test_variations.py` for ingredient customization, including adding, removing, swapping, and editing ingredient lines.

Verified that:
- The new add-ingredient regression test failed before the implementation.
- Changes remain isolated to the selected variation.
- The source recipe and another variation remain unchanged.
- Existing ownership restrictions remain intact.

### Verification
- Focused Docker variation tests: **9 passed**.
- Full Docker test suite: **52 passed**.
- Task-file `git diff --check` passed.
- No database migration required.

### Fix Commit
`1f682d5` — Support ingredient customization in private variations

### Documentation Commit
24bf5b7