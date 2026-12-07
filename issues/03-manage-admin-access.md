---
title: Manage Admin access
labels:
  - ready-for-agent
type: HITL
---

# Manage Admin access

## What to build

Provide a controlled, non-public bootstrap process for designating the first Admin when no Admin exists. After bootstrap, an Admin can grant or revoke Admin access for another account, but cannot revoke their own access or remove the last Admin.

User stories: 39–40; initial Admin designation and access-management decisions in Implementation Decisions.

## Acceptance criteria

- [ ] A controlled setup flow can designate an existing eligible account as the first Admin without requiring an existing Admin, and an ordinary visitor cannot self-register as Admin.
- [ ] The first-Admin bootstrap can be used only once; after an Admin is designated, further Admin role changes require an existing Admin.
- [ ] An Admin can grant or revoke another account's Admin access.
- [ ] An Admin cannot revoke their own Admin access or remove the final Admin; rejected attempts leave access unchanged and report the reason.
- [ ] Non-Admin members cannot access Admin-only role management.
- [ ] Flask/MySQL integration tests verify initial bootstrap, role changes, last-Admin protection, and authorization through externally observable outcomes.

## Blocked by

- [02-register-and-manage-member-accounts.md](./02-register-and-manage-member-accounts.md)
