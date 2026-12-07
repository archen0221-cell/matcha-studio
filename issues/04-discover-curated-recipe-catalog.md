---
title: Discover the curated recipe catalog
labels:
  - ready-for-agent
type: AFK
---

# Discover the curated recipe catalog

## What to build

Make a public catalog of curated matcha beverages available to guests, with recipe detail pages and discovery search, filters, and sorting. Seed six text-based recipes—three winter Seasonal and three Classic/year-round—and the initial controlled tags independently of the Admin management interface.

User stories: 1–9; launch catalog and visual design requirements.

## Acceptance criteria

- [ ] A guest can browse the six seeded curated recipes and open a detail page showing title, ingredient lines, preparation steps, preparation time, servings, and tags.
- [ ] Search matches recipe titles and ingredient names; tag filters combine with AND behavior, and preparation-time and minimum-rating filters narrow results. Unrated recipes remain visible when no minimum-rating filter is selected.
- [ ] Results can be sorted by newest, highest rating, shortest preparation time, and title. Newest uses the recipe's first public approval date, not its creation date or most recent revision date; in highest-rated order, unrated recipes appear after rated recipes.
- [ ] The initial seed data contains three winter Seasonal recipes and three Classic/year-round recipes with accurate tags; the tag seed does not require the Admin UI.
- [ ] Guest browsing works without an account, and the responsive café-inspired interface remains usable at narrow viewport widths.
- [ ] Browser acceptance and Flask/MySQL integration tests verify visible catalog results and filter/sort outcomes.

## Blocked by

- [01-boot-application-shell.md](./01-boot-application-shell.md)
