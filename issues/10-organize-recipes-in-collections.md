---
title: Organize recipes in collections
labels:
  - ready-for-agent
type: HITL
---

# Organize recipes in collections

## What to build

Give each Member a non-deletable Favorites collection and allow them to manage other collections. New collections default to private; owners can make collections public or private and organize approved public recipes in multiple collections. Public collections are guest-browsable and searchable without exposing a broader user profile.

User stories: 57–65.

## Acceptance criteria

- [ ] A Favorites collection is automatically created for every Member. Its owner can rename it, clear it, and make it public or private, but cannot delete it; additional collections can be created, renamed, edited, and deleted and default to private.
- [ ] A Member can add/remove approved public recipes from multiple collections; Pending, Rejected, withdrawn recipes, and private variations cannot be added or exposed.
- [ ] Deleting an additional collection removes only that collection and its recipe associations; it does not delete recipes or remove them from other collections.
- [ ] Owners can view private collections; other Members and guests cannot. Public collections are guest-accessible, searchable by name, sorted by recent update, and attributed by display name without a public profile, likes, follows, or comments.
- [ ] When a recipe is unpublished, it disappears from public collections but remains as a private-collection placeholder with enough identifying information for its owner to recognize the saved recipe. The placeholder does not expose unavailable recipe content publicly and becomes available again if republished.
- [ ] Browser acceptance and Flask/MySQL integration tests verify collection CRUD, privacy, guest visibility, recipe restrictions, and unpublished-recipe behavior.

## Blocked by

- [02-register-and-manage-member-accounts.md](./02-register-and-manage-member-accounts.md)
- [04-discover-curated-recipe-catalog.md](./04-discover-curated-recipe-catalog.md)
