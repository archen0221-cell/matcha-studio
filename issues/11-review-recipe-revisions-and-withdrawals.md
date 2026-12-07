---
title: Review published recipe revisions and withdrawals
labels:
  - ready-for-agent
type: HITL
---

# Review published recipe revisions and withdrawals

## What to build

Allow creators to prepare approved-recipe changes as private Draft revisions and submit them for Admin review while the current approved version remains public. Admins classify a revision as Minor or Substantial when approving it. Preserve review history; notify prior reviewers and collection savers in-app only after an approved Substantial change. Provide an Admin-reviewed withdrawal path that archives an approved recipe and its history.

User stories: 41–46 and published-recipe withdrawal behavior in Further Notes/Implementation Decisions.

## Acceptance criteria

- [ ] A creator can prepare and submit a Draft revision. Submission freezes it as Pending; the creator cannot edit it while Pending and must withdraw it to Draft before making changes. The current approved version remains publicly visible throughout review.
- [ ] An Admin can approve a Pending revision and classify it as Minor or Substantial, or reject it with a reason visible to the creator. After rejection, the creator can edit the same revision and resubmit it.
- [ ] An Admin cannot approve or reject their own revision.
- [ ] Minor changes (title, typo, tag, or small metadata correction) do not generate substantial-change notices; Substantial changes (ingredients, quantities, servings, or preparation steps) retain existing reviews and show an update notice.
- [ ] Only after a Substantial revision is approved, an in-app notice is sent to prior reviewers and Members who saved the recipe in any collection. No notice is sent when a revision is submitted or remains Pending, and no email notice is sent.
- [ ] A creator can request withdrawal of an approved recipe; an Admin can approve or reject the request. If approved, the recipe is removed from public discovery while its history is archived and private variations remain unchanged; if rejected, the approved recipe remains publicly available.
- [ ] Browser acceptance and Flask/MySQL integration tests verify revision moderation, public-version stability, classification, notices, review retention, and withdrawal behavior.

## Blocked by

- [03-manage-admin-access.md](./03-manage-admin-access.md)
- [05-maintain-curated-recipes-and-tags.md](./05-maintain-curated-recipes-and-tags.md)
- [06-submit-and-moderate-community-recipes.md](./06-submit-and-moderate-community-recipes.md)
- [09-rate-and-review-approved-recipes.md](./09-rate-and-review-approved-recipes.md)
- [10-organize-recipes-in-collections.md](./10-organize-recipes-in-collections.md)
