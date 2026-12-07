---
title: View reliable gram conversions
labels:
  - ready-for-agent
type: AFK
---

# View reliable gram conversions

## What to build

Preserve creator-entered quantities and units and add a display-only grams view for ingredient lines in both curated and community recipes. Convert only where standard or Admin-managed ingredient/alias factors are reliable; leave unsupported units as entered. Admins can maintain recognized ingredient aliases and conversion factors.

User stories: 10, 21–24, 38, and 47–50.

## Acceptance criteria

- [ ] A viewer can switch between original measurements and a grams view on curated and community recipe details without changing stored recipe values.
- [ ] Mass units convert to grams using standard conversions; volume/count units convert only when a reliable ingredient-specific factor exists. Unsupported conversions retain the original value and unit.
- [ ] Volume units use these standards: 1 tsp = 5 mL, 1 tbsp = 15 mL, and 1 US cup = 240 mL. Water converts at approximately 1 g/mL; converted gram values display to one decimal place.
- [ ] Admins can associate recognized ingredient aliases with the appropriate canonical ingredient and maintain ingredient-specific conversion factors. A factor for one ingredient is never applied to a different ingredient; unrecognized names or units never receive guessed conversions.
- [ ] Conversion behavior is verified for both curated and community ingredient records, including known, unknown, and water cases, using observable application results and persisted original values.

## Blocked by

- [03-manage-admin-access.md](./03-manage-admin-access.md)
- [04-discover-curated-recipe-catalog.md](./04-discover-curated-recipe-catalog.md)
- [05-maintain-curated-recipes-and-tags.md](./05-maintain-curated-recipes-and-tags.md)
