# PRD Changelog

This document tracks substantive changes I made to the original AI-generated PRD during the review process. Each change includes the original requirement or omission, the revised wording, the reason for the change, and the related Git commits.

## Change 1: Ingredient Measurement Conversion

**Section:** Implementation Decisions

**Original wording:**

> Creators may use familiar input units; grams are preferred for dry matcha, but other units are allowed when a reliable conversion exists.

**Revised wording:**

> Creators may enter ingredients using familiar measurement units, with grams preferred for dry matcha powder. The application must preserve the original quantities and units entered by the creator. Gram equivalents should be displayed only when a reliable, ingredient-specific conversion is available. If a conversion is unavailable, the original measurement must remain displayed without attempting to estimate a gram equivalent.

**Reason for change:**

The original wording was too restrictive because it could make users think they were only allowed to enter measurements that had a reliable gram conversion. I wanted users to be able to enter familiar measurements even when a gram conversion was unavailable, while still preventing inaccurate estimates.

**Evidence:**

- Original AI-generated PRD: Git commit `04cd97b`.
- PRD revision: Git commit `076a9e0` – Clarify ingredient measurement conversion requirements.
- Changelog documentation: Git commit `80e68bc` – Document PRD measurement conversion revision.
- Changelog clarification: Git commit `b73c030` – Clarify PRD changelog reasoning.

## Change 2: Clarify Report Outcome Notifications

**Section:** Implementation Decisions

**Original wording:**

> Restrict reports to logged-in members, one active report per member/item. Use Inappropriate, Spam/unrelated, Inaccurate/misleading, or Other reasons; Other requires a note. Reports are private and do not automatically hide content. Admins can dismiss reports, hide/remove reviews, or unpublish recipes with a reason visible to the creator. Removed reviews are excluded from ratings. Send private in-app report outcome notices to reporters and affected authors when action is taken.

**Revised wording:**

> Restrict reports to logged-in members, one active report per member/item. Use Inappropriate, Spam/unrelated, Inaccurate/misleading, or Other reasons; Other requires a note. Reports are private and do not automatically hide content. Admins can dismiss reports, hide/remove reviews, or unpublish recipes with a reason visible to the creator. Removed reviews are excluded from ratings. Notify the reporter in-app whenever a report is dismissed or resolved. When an Admin takes moderation action, notify the affected recipe or review author in-app with the Admin's explanation. Never expose the reporter's identity to the affected author.

**Reason for change:**

The original wording was ambiguous about who receives a notification and when. I separated the notification requirements so that reporters are notified when their reports are dismissed or resolved, while affected authors are notified when moderation action is taken. I also explicitly stated that the reporter's identity must remain private to protect users who submit reports.

**Evidence:**

- Original AI-generated PRD: Git commit `04cd97b`.
- PRD revision: Git commit `e227436` – Clarify report outcome notifications.

## Change 3: Clarify Report Retention After Account Deletion

**Section:** Implementation Decisions

**Original wording:**

The original PRD did not specify how reports should be handled when a member deletes their account.

**Revised wording:**

> When an account is deleted, remove reports filed by that Member. Reports about the Member's content may be retained when needed for moderation records, but must not retain or expose the deleted Member's personal information.

**Reason for change:**

The original account-deletion requirements explained which personal information and user contributions would be removed, but did not address reports. I added this requirement to clarify that reports filed by a deleted member should be removed, while reports concerning that member's content may be retained when necessary for moderation records. The revision also makes clear that retained reports cannot expose the deleted member's personal information.

**Evidence:**

- Original AI-generated PRD: Git commit `04cd97b`.
- PRD revision: Git commit `2a4a2a1` – Clarify report retention after account deletion.

## Change 4: Clarify Former Member Recipe Attribution

**Section:** Implementation Decisions

**Original wording:**

> Provide two permanent account-deletion choices, with full deletion as the default. Full deletion removes personal data, all collections and variations, pending/rejected submissions, approved recipes, and reviews/ratings. The alternative retains approved public recipes under Former member attribution but removes the member's personal data, collections, variations, pending/rejected submissions, and reviews/ratings. Explain consequences before final confirmation.

**Revised wording:**

> Provide two permanent account-deletion choices, with full deletion as the default. Full deletion removes personal data, all collections and variations, pending/rejected submissions, approved recipes, and reviews/ratings. The alternative retains approved public recipes with only "Former member" as the creator attribution. Retained recipes must not expose or link to the deleted Member's former display name, email address, account, or profile information. All other personal data, collections, variations, pending/rejected submissions, and reviews/ratings are removed. Explain consequences before final confirmation.

**Reason for change:**

The original wording introduced "Former member" attribution but did not explicitly explain what information could remain visible or whether retained recipes could still link to the deleted member's account. I revised the requirement to make the privacy expectations more specific. Retained recipes can remain publicly available, but they must not expose or link to the deleted member's former display name, email, account, or profile information.

**Evidence:**

- Original AI-generated PRD: Git commit `04cd97b`.
- PRD revision: Git commit `24f3648` – Clarify Former member recipe attribution.