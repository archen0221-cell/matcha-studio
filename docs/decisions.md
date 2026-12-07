# Grill Session Decisions

This document records decisions where I chose a different approach from the AI agent's recommendation during the grill session.

## Decision 1: Creator Reviews (Rounds 3–4, 11)

- **My Decision:** Creators cannot submit ratings or reviews for their own recipes.
- **Reason:** I wanted to avoid biased reviews, so I removed the ability for creators to review their own recipes. This helps keep ratings and reviews more trustworthy.
- **Evidence:** `docs/grill-transcript.md` — Rounds 3–4 and 11.

## Decision 2: Recipe Tag Selection (Round 5)

- **My Decision:** Creators can select multiple tags from a controlled list. Admins manage the available tags and can review or correct them.
- **Reason:** I wanted creators to have control over how their recipes are categorized while still keeping the tags consistent. Having Admins manage the tag options also allows incorrect tags to be corrected.
- **Evidence:** `docs/grill-transcript.md` — Round 5.

## Decision 3: Water Measurement Conversion (Rounds 9 and 13)

- **My Decision:** Water should also be convertible to grams, while preserving the original measurement.
- **Reason:** I wanted all ingredients to be able to be converted into grams so people wouldn't have to constantly switch the measurements on their scale while making a recipe.
- **Evidence:** `docs/grill-transcript.md` — Rounds 9 and 13.

## Decision 4: Account Deletion Options (Round 10)

- **My Decision:** Users can choose between fully deleting their account and contributions or keeping approved public recipes attributed to "Former member." Full deletion is the default.
- **Reason:** I wanted users to have control over their data. They should be able to completely remove their contributions or choose to keep approved recipes available for the community. The consequences should be clear before they confirm because full deletion is permanent.
- **Evidence:** `docs/grill-transcript.md` — Round 10.

## Decision 5: Public and Private Collections (Round 14)

- **My Decision:** Users can create multiple public or private collections, and guests can browse public collections without needing to view a user's full profile.
- **Reason:** I wanted users to be able to organize and share recipes with others while still keeping their personal account information private. Public collections make it easier for people to discover recipes, while private collections give users a place to save recipes just for themselves.
- **Evidence:** `docs/grill-transcript.md` — Round 14.