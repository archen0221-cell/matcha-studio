---
title: Submit and moderate community recipes
labels:
  - ready-for-agent
type: HITL
---

# Submit and moderate community recipes

## What to build

Let Members prepare private editable Drafts and submit matcha-beverage recipes for Admin review. Implement the Draft → Pending → Approved or Rejected lifecycle, creator-facing submission status and feedback, and Admin decisions. Pending content is frozen; creators can withdraw Pending to Draft, delete Draft/Rejected submissions, and revise/resubmit the same rejected submission.

User stories: 19–36 and 40.

## Acceptance criteria

- [ ] A Member can save a private Draft with title, ingredient lines, preparation steps, preparation time, servings, and at least one controlled tag; ingredient names are free text, quantities are positive, and units are selected from supported units or Other with a label.
- [ ] Dry matcha powder, prepared matcha liquid, and preparation water can be entered distinctly; water has its own ingredient line. Creators select tags from the controlled list, and Admins confirm or correct them during approval. Hot/Iced are jointly allowed only when instructions support both.
- [ ] Submitting changes the Draft to frozen Pending; the creator can see it, guests cannot, and the creator can neither edit nor delete it. The creator must withdraw it to Draft before making changes.
- [ ] An Admin can approve a Pending submission for public discovery or reject it with one required reason: Missing information, Incorrect instructions, Duplicate recipe, Inappropriate content, Invalid ingredients, or Other. An explanation is optional for the first five reasons and required for Other.
- [ ] The creator sees the decision and rejection reason, can revise and resubmit the same rejected submission to Pending, and can delete Draft or Rejected submissions.
- [ ] An Admin cannot approve or reject their own community submission; non-Admins cannot perform moderation actions.
- [ ] Approval publishes the reviewed version as a public recipe. The creator cannot directly edit the approved version; any changes must use the separate [recipe revision workflow](./11-review-recipe-revisions-and-withdrawals.md).
- [ ] An approved community recipe appears in guest discovery and detail pages with its approved content and Admin-confirmed tags.
- [ ] Browser acceptance and Flask/MySQL integration tests verify each state transition, privacy boundary, validation, and resulting public visibility.

## Blocked by

- [02-register-and-manage-member-accounts.md](./02-register-and-manage-member-accounts.md)
- [03-manage-admin-access.md](./03-manage-admin-access.md)
- [04-discover-curated-recipe-catalog.md](./04-discover-curated-recipe-catalog.md)
- [05-maintain-curated-recipes-and-tags.md](./05-maintain-curated-recipes-and-tags.md)
