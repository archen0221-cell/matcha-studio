---
title: Save private recipe variations
labels:
  - ready-for-agent
type: HITL
---

# Save private recipe variations

## What to build

Let a Member save multiple optionally named private variations of an approved recipe. Each variation is an independent snapshot of its source ingredients and inherited preparation instructions. Members can add, remove, swap, or adjust ingredient lines and change serving yield with proportional ingredient scaling. A variation remains accessible and usable if its source is unpublished or removed from public discovery. A variation can be copied into a separate community-recipe Draft, never shared directly.

User stories: 51–56.

## Acceptance criteria

- [ ] A Member can save and revisit multiple named or unnamed variations from an approved recipe; another Member and guests cannot view, search, or share them.
- [ ] A saved variation preserves a snapshot of source details and remains unchanged when the source recipe is revised or unpublished; its owner can still access and use it if the source is unpublished or removed from public discovery.
- [ ] The owner can add, remove, swap, or change ingredient quantities and serving yield; changing servings scales ingredient quantities proportionally from the variation's current serving yield, while inherited preparation instructions remain unchanged.
- [ ] A variation preserves its original ingredient quantities and units. Its ingredient lines support the display-only gram conversion from Issue 7 when a reliable conversion is available; converting never overwrites stored values.
- [ ] A Member can copy a variation into a separate editable community Draft without exposing or mutating the private variation.
- [ ] Browser acceptance and Flask/MySQL integration tests verify owner-only access, snapshot behavior, customization, scaling, and copy-to-Draft behavior.

## Blocked by

- [02-register-and-manage-member-accounts.md](./02-register-and-manage-member-accounts.md)
- [04-discover-curated-recipe-catalog.md](./04-discover-curated-recipe-catalog.md)
- [07-view-reliable-gram-conversions.md](./07-view-reliable-gram-conversions.md)
