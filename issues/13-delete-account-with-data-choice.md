---
title: Delete an account with the chosen data outcome
labels:
  - ready-for-agent
type: HITL
---

# Delete an account with the chosen data outcome

## What to build

Let a Member permanently delete their account after reviewing clear consequences. Full deletion is the default and removes personal data, collections, private variations, pending/rejected submissions, approved recipes, and reviews/ratings. The explicit alternative retains approved public recipes under “Former member” attribution while removing the other agreed personal data. Remove reports filed by the deleted Member; retain reports about their content without personal attribution where needed for moderation records.

User stories: 78–82; report-retention behavior confirmed during issue breakdown.

## Acceptance criteria

- [ ] Before confirmation, the Member sees clear consequences for both choices; full deletion is selected by default and requires an explicit final confirmation.
- [ ] Full deletion permanently removes the account’s personal information, collections, variations, pending/rejected submissions, approved community recipes, and reviews/ratings; public ratings are recalculated.
- [ ] The explicit retain-recipes choice removes the same personal and private data and reviews, but keeps approved community recipes public with only “Former member” as the creator attribution. The retained recipes do not expose or link to the deleted Member’s former display name, email, account, or profile information.
- [ ] Reports filed by the deleted Member are removed. Reports about their content may be retained when needed for moderation records, but do not expose the deleted Member’s personal information.
- [ ] Deletion leaves no access to the removed account or its private content; retained public recipes remain browsable only in the explicitly chosen retention case.
- [ ] Browser acceptance and Flask/MySQL integration tests verify both deletion choices, report handling, privacy, and resulting public catalog/rating behavior.

## Blocked by

- [02-register-and-manage-member-accounts.md](./02-register-and-manage-member-accounts.md)
- [06-submit-and-moderate-community-recipes.md](./06-submit-and-moderate-community-recipes.md)
- [08-save-private-recipe-variations.md](./08-save-private-recipe-variations.md)
- [09-rate-and-review-approved-recipes.md](./09-rate-and-review-approved-recipes.md)
- [10-organize-recipes-in-collections.md](./10-organize-recipes-in-collections.md)
- [11-review-recipe-revisions-and-withdrawals.md](./11-review-recipe-revisions-and-withdrawals.md)
- [12-review-reports-about-recipes-and-reviews.md](./12-review-reports-about-recipes-and-reviews.md)
