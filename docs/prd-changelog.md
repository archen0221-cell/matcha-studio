# PRD Changelog

This document tracks substantive changes I made to the original AI-generated PRD.

## Change 1: Ingredient Measurement Conversion

Change 1: Ingredient Measurement Conversion

Section: Implementation Decisions

Original wording:

"Creators may use familiar input units; grams are preferred for dry matcha, but other units are allowed when a reliable conversion exists."

Revised wording:

"Creators may enter ingredients using familiar measurement units, with grams preferred for dry matcha powder. The application must preserve the original quantities and units entered by the creator. Gram equivalents should be displayed only when a reliable, ingredient-specific conversion is available. If a conversion is unavailable, the original measurement must remain displayed without attempting to estimate a gram equivalent."

**Reason for change:**
The original wording was too restrictive and why users should be able to enter measurements even when a reliable gram conversion is unavailable.

**Evidence:**
[Link to the Git commit or include the relevant commit hash.]