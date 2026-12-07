---
title: Boot the application shell
labels:
  - ready-for-agent
type: AFK
---

# Boot the application shell

## What to build

Create the runnable Flask/MySQL foundation for Matcha Studio, including the initial database migration and a responsive guest-facing application shell in the agreed sage-green, cream, and neutral café style. Provide a clear database readiness/smoke path so later feature slices can be exercised end-to-end.

User stories: foundation for all stories; visual design in the PRD Solution.

## Acceptance criteria

- [ ] The application can be started using documented local configuration and connects to MySQL; applying migrations to an empty database succeeds.
- [ ] A guest can load the responsive Matcha Studio shell and navigate its initial public entry point.
- [ ] An automated smoke test verifies the public response and database readiness behavior without relying on implementation details.
- [ ] The visual shell follows the agreed minimalist matcha-café palette and supports a usable narrow viewport.

## Blocked by

None - can start immediately.
