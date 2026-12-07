---
title: Maintain curated recipes and controlled tags
labels:
  - ready-for-agent
type: AFK
---

# Maintain curated recipes and controlled tags

## What to build

Give Admins an end-to-end way to create, edit, and remove curated recipes and manage the controlled recipe-tag options. Start with the seeded catalog and tag list; initial seed creation must remain independent of this Admin interface.

User stories: 24–25, 36–37.

## Acceptance criteria

- [ ] An Admin can create, edit, and remove a curated recipe and see the resulting public catalog state.
- [ ] Removing a curated recipe from public availability follows the agreed unpublished-recipe behavior: it is excluded from public discovery and collections, remains as an unavailable placeholder in private collections, and existing private variation snapshots and source references remain intact without dangling records. If republished, its private collection references become available again.
- [ ] An Admin can manage the available tag options, beginning with Seasonal, Classic, Iced, Hot, Fruity, Creamy, and Sweet; members cannot create arbitrary tags.
- [ ] Recipes can carry multiple tags, and Hot plus Iced is accepted only when the recipe instructions support both serving styles.
- [ ] Seasonal is not assigned or rotated automatically based on the calendar. A creator may select it on a submission, but an Admin manually confirms or corrects the tag during approval and manages it on curated recipes.
- [ ] Admins can correct inaccurate or inappropriate tags on curated content; public discovery reflects the saved tag changes.
- [ ] A non-Admin cannot use curated-recipe or tag-management actions.
- [ ] Browser acceptance and Flask/MySQL integration tests verify Admin operations, validation, and guest-visible results.

## Blocked by

- [01-boot-application-shell.md](./01-boot-application-shell.md)
- [03-manage-admin-access.md](./03-manage-admin-access.md)
- [04-discover-curated-recipe-catalog.md](./04-discover-curated-recipe-catalog.md)
