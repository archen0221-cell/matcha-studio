# PRD Changelog

This document tracks substantive changes I made to the original AI-generated PRD.

## Change 1: Ingredient Measurement Conversion

**Section:** Implementation Decisions

**Original wording:**

"Creators may use familiar input units; grams are preferred for dry matcha, but other units are allowed when a reliable conversion exists."

**Revised wording:**

"Creators may enter ingredients using familiar measurement units, with grams preferred for dry matcha powder. The application must preserve the original quantities and units entered by the creator. Gram equivalents should be displayed only when a reliable, ingredient-specific conversion is available. If a conversion is unavailable, the original measurement must remain displayed without attempting to estimate a gram equivalent."

**Reason for change:**

The original wording was too restrictive because it could make users think they were only allowed to enter measurements that had a reliable gram conversion. I wanted users to be able to enter familiar measurements even when a gram conversion was unavailable, while still preventing inaccurate estimates.

**Evidence:**

- Original AI-generated PRD: Git commit `04cd97b`.
- PRD revision: Git commit `076a9e0` – Clarify ingredient measurement conversion requirements.
- Changelog documentation: Git commit `80e68bc` – Document PRD measurement conversion revision.
