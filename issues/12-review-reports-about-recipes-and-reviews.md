---
title: Review reports about recipes and reviews
labels:
  - ready-for-agent
type: HITL
---

# Review reports about recipes and reviews

## What to build

Allow logged-in Members to privately report public recipes or reviews to Admins, with one active report per member/item. Reports enter an Admin queue without automatically hiding the reported content. Admins can dismiss reports or take the agreed action; report outcomes are delivered in-app without exposing the reporter.

User stories: 70–77.

## Acceptance criteria

- [ ] A logged-in Member can report an approved recipe or public review using Inappropriate, Spam/unrelated, Inaccurate/misleading, or Other; Other requires a written note. A Member cannot submit another report for the same item while their report is unresolved, but may report it again after the prior report is dismissed or resolved.
- [ ] Reports and reporter identity are visible only to the reporter and Admins; filing a report does not automatically hide content.
- [ ] An Admin can review and dismiss a report, hide/remove a confirmed problematic review, or unpublish a confirmed problematic recipe. The Admin must provide an explanation when taking moderation action; the affected author can see it.
- [ ] When a recipe is unpublished because of a report, it disappears from public discovery and public collections, remains as an unavailable placeholder in private collections, and existing private variations remain unchanged.
- [ ] A hidden/removed review no longer contributes to the public average or rating count; action on a recipe changes its public visibility as agreed.
- [ ] The reporter receives an in-app notice when a report is dismissed or resolved. When action is taken, the affected author receives an in-app notice with the Admin’s explanation. Reporter identity remains private and is not exposed to the affected author.
- [ ] Browser acceptance and Flask/MySQL integration tests verify report privacy, moderation outcomes, notices, and rating recalculation.

## Blocked by

- [03-manage-admin-access.md](./03-manage-admin-access.md)
- [06-submit-and-moderate-community-recipes.md](./06-submit-and-moderate-community-recipes.md)
- [09-rate-and-review-approved-recipes.md](./09-rate-and-review-approved-recipes.md)
