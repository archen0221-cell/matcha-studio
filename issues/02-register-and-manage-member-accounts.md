---
title: Register and manage verified member accounts
labels:
  - ready-for-agent
type: HITL
---

# Register and manage verified member accounts

## What to build

Allow visitors to create verified email/password accounts with unique email addresses and display names, sign in/out, recover passwords by email, and manage their own display name, email, and password. Keep email and account details private; public attribution uses display names only. A changed email is not used for recovery until verified.

User stories: 11–18.

## Acceptance criteria

- [ ] A visitor can register with a unique email, password, and display name, verify the email, and sign in; duplicate email or display name is rejected with a clear result.
- [ ] Passwords are securely hashed and never stored in plain text. Password-reset links expire and can be used only once.
- [ ] A signed-in member can sign out, request an email password-reset link, and use a valid link to recover access without an Admin changing the password.
- [ ] A member can change their display name, email, and password. A changed email remains pending until verified; the existing verified email remains the recovery address until then.
- [ ] Guest-facing recipes and reviews never expose email or account details. Authorization tests confirm members cannot access or modify another member's account, guests cannot access member-only pages, and unverified accounts cannot use member-only features.
- [ ] Browser acceptance and Flask/MySQL integration tests verify these observable account, authorization, and privacy behaviors.

## Blocked by

- [01-boot-application-shell.md](./01-boot-application-shell.md)
