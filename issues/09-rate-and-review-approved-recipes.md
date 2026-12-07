---
title: Rate and review approved recipes
labels:
  - ready-for-agent
type: AFK
---

# Rate and review approved recipes

## What to build

Let Members submit one editable/deletable review per approved recipe: a required 1–5 rating with optional written feedback. Recipe creators cannot review their own recipes. Show eligible public ratings and reviews with public display names, average to one decimal place, and the eligible rating count.

User stories: 66–69.

## Acceptance criteria

- [ ] A signed-in Member can submit one 1–5 rating with optional text for an approved recipe, then edit or delete their own review; a second review is not created.
- [ ] A recipe creator cannot submit a rating or review on their own recipe, and reviews are not accepted for unpublished recipes.
- [ ] The public average and rating count include only eligible reviews and recalculate when a review is created, edited, or deleted.
- [ ] Guests can see eligible written reviews with only the reviewer's public display name and review content; email and other private account details are never shown.
- [ ] When a recipe becomes unpublished, its reviews are hidden from public view while it is unavailable but are not deleted solely because of unpublishing.
- [ ] Recipes with no eligible reviews show no misleading zero-star average; their eligible count is zero.
- [ ] Browser acceptance and Flask/MySQL integration tests verify eligibility, ownership, editing/deletion, and displayed rating calculations.

## Blocked by

- [02-register-and-manage-member-accounts.md](./02-register-and-manage-member-accounts.md)
- [04-discover-curated-recipe-catalog.md](./04-discover-curated-recipe-catalog.md)
