---
title: Matcha Studio — Recipe Discovery and Drink Customization
labels:
  - ready-for-agent
---

# Matcha Studio — Recipe Discovery and Drink Customization

## Problem Statement

People looking for new matcha drinks need one place to discover reliable recipes, understand their ingredients and preparation, and experiment with drink variations. A static recipe list does not let people find recipes by ingredients, style, preparation time, or community rating, and it gives members no way to preserve their own adaptations or contribute recipes safely.

The project also needs to demonstrate practical account authentication, relational data, CRUD behavior, moderation, and input validation in a usable web application.

## Solution

Build Matcha Studio as a matcha-beverage discovery and customization platform. Guests can browse, search, filter, sort, and view approved recipes. Verified members can submit community recipes for Admin review, save private variations and collections, review recipes, and report problematic content. Admins curate the starter catalog, manage controlled tags and conversion references, moderate submissions and reports, and manage Admin access.

Launch with six curated drinks: three winter-seasonal and three Classic/year-round. Use a minimalist sage-green, cream, and neutral café-inspired interface. The application uses Flask and MySQL. Recipe images are not part of MVP.

## User Stories

### Public discovery

1. As a guest, I want to browse approved curated and community recipes without registering, so that I can discover matcha drinks before creating an account.
2. As a guest, I want to search recipe titles and ingredient names, so that I can find drinks relevant to a name or ingredient I have in mind.
3. As a guest, I want to filter recipes by one or more tags, so that I can narrow results to the styles I want.
4. As a guest, I want multiple selected tag filters to require every selected tag, so that combining tags produces a more precise result set.
5. As a guest, I want to filter recipes by maximum preparation time, so that I can find drinks that fit the time I have available.
6. As a guest, I want to filter recipes by minimum average rating, so that I can focus on well-reviewed drinks.
7. As a guest, I want to sort recipes by first publication date, highest rating, shortest preparation time, or title, so that I can compare and browse them in useful ways.
8. As a guest, I want unrated recipes to appear after rated recipes in highest-rated order, so that a lack of reviews is not treated as a zero-star rating.
9. As a guest, I want to view a recipe’s ingredient quantities, units, serving yield, preparation time, steps, tags, and community feedback, so that I can decide whether and how to make it.
10. As a guest, I want to switch a recipe’s ingredient display to gram equivalents when reliable conversions exist, so that I can use a consistent measurement view without changing the recipe’s original measurements.

### Accounts and identity

11. As a visitor, I want to register with a unique email address, password, and unique public display name, so that I can use member features and receive clear attribution.
12. As a new member, I want to verify my email address, so that it can be used reliably for account recovery.
13. As a member, I want to sign in and out with my email and password, so that my private collections and variations remain associated with my account.
14. As a member who forgets a password, I want to request an email reset link, so that I can regain access without an Admin changing my password.
15. As a member, I want to change my display name, email, and password, so that I can keep my account details current.
16. As a member changing my email, I want to verify the new address before it becomes my recovery address, so that recovery remains dependable.
17. As a member, I want my email address and account details kept private, so that public recipe and review attribution does not expose personal information.
18. As a visitor, I want to see public display names on recipes, reviews, and public collections without opening a public user profile, so that contributions are attributed without exposing broader account activity.

### Recipe creation and moderation

19. As a member, I want to create and save an editable private Draft, so that I can prepare a recipe before submitting it.
20. As a member, I want a recipe to include a title, ingredient lines, preparation steps, preparation time, and serving yield, so that other people can make and compare it.
21. As a member, I want to enter free-text ingredient names with positive numeric quantities and units, so that I can describe recipes flexibly while providing usable measurements.
22. As a member, I want to choose familiar metric or US cooking units and enter a label when I select Other, so that uncommon measurements remain understandable.
23. As a member, I want dry matcha powder, prepared matcha liquid, and water used to prepare matcha represented as distinct ingredients, so that powder quantities are never confused with liquid quantities.
24. As a member, I want to choose at least one controlled tag, including Seasonal, Classic, Hot, Iced, Fruity, Creamy, or Sweet, so that people can find my recipe consistently.
25. As a member, I want to assign multiple accurate tags, including both Hot and Iced only when the instructions support both, so that discovery labels match the actual drink.
26. As a member, I want to submit my Draft for review, so that it can be considered for the public catalog.
27. As a member, I want a submitted recipe to become frozen Pending content visible to me but not public, so that the version an Admin reviews cannot change underneath them.
28. As a member, I want to withdraw a Pending submission back to Draft, so that I can correct it without waiting for a rejection.
29. As a member, I want to see whether my submission is Draft, Pending, Approved, or Rejected, so that I know what actions are available and whether it is public.
30. As a member, I want to see an Admin’s rejection reason, so that I understand what needs correction.
31. As a member, I want to revise and resubmit the same rejected recipe, so that I can address feedback without creating a duplicate.
32. As a member, I want to delete my Draft or Rejected submission, so that unpublished work I no longer want is removed.
33. As an Admin, I want to review Pending recipes and approve or reject them, so that only reviewed community recipes enter public discovery.
34. As an Admin, I want rejection reasons selected from Missing information, Incorrect instructions, Duplicate recipe, Inappropriate content, Invalid ingredients, or Other, so that feedback is consistent.
35. As an Admin selecting Other, I want to enter a written explanation, so that the creator receives useful feedback.
36. As an Admin, I want to correct inaccurate or inappropriate creator-selected tags during review, so that public discovery tags remain consistent.
37. As an Admin, I want to manage curated recipes and the available tag options, so that the starter catalog and controlled vocabulary stay useful.
38. As an Admin, I want to manage ingredient aliases and supported conversion factors, so that the gram view can convert recognized ingredients without guessing.
39. As an Admin, I want to grant or revoke Admin access for another account but not remove my own access or the last Admin, so that trusted administration can grow without leaving the application unmanaged.
40. As an Admin who submitted a community recipe, I want another Admin to decide its submission, so that no Admin approves their own contribution.

### Recipe revisions and measurements

41. As a recipe creator, I want to prepare an approved-recipe edit as a private Draft revision, so that the current public version remains available while the change is reviewed.
42. As a member viewing an approved recipe with a Pending revision, I want to keep seeing the current approved version, so that unreviewed changes do not replace trusted public content.
43. As an Admin, I want to classify an approved revision as Minor or Substantial, so that the response reflects how much the recipe changed.
44. As a member, I want Minor revisions such as title, typo, tag, or small metadata fixes to leave reviews unchanged without extra notices, so that small corrections do not create unnecessary disruption.
45. As a member, I want Substantial revisions to preserve existing reviews while clearly marking the recipe as changed, so that previous feedback remains available with the right context.
46. As a member who reviewed or saved a recipe, I want an in-app notice when a Substantial revision is approved, so that I know the recipe changed.
47. As a recipe creator, I want to enter ingredient measurements in familiar units while retaining the original quantities and units, so that recipe authoring does not force premature conversion.
48. As a recipe viewer, I want mass units converted to grams and volume or count units converted only when a reliable ingredient-specific factor exists, so that displayed gram values do not imply false precision.
49. As a recipe viewer, I want unsupported conversions to remain in their original unit and water to convert using its known density, so that the gram view is useful without guessing.
50. As a recipe viewer, I want converted grams rounded to one decimal place, so that measurements are readable while the original values remain intact.
51. As a member, I want changing a variation’s serving yield to scale ingredient quantities proportionally, so that I can adapt a drink for a different number of servings.

### Private variations and collections

52. As a member, I want to save multiple optionally named private variations of an approved recipe, so that I can revisit and distinguish my own experiments.
53. As a member, I want a variation to snapshot its source recipe and retain its own ingredient quantities and serving yield, so that later source edits do not silently change my saved drink.
54. As a member, I want to add, remove, swap, or adjust ingredients in a variation while retaining the source preparation steps, so that customization remains focused on the drink’s ingredients.
55. As a member, I want my variations to remain private and unchanged if the source recipe is revised or unpublished, so that my personal experiments remain under my control.
56. As a member, I want to copy a private variation into a separate community-recipe Draft, so that I can contribute it without directly sharing or changing the private version.
57. As a member, I want an automatically created Favorites collection that I can rename, clear, and make public or private, so that I always have a place to save recipes while retaining control over its visibility.
58. As a member, I want to create, rename, edit, and delete additional collections, so that I can organize approved recipes around my own interests.
59. As a member, I want new collections to start private and to be explicitly changeable to public, so that my saved recipes are private by default.
60. As a member, I want to add or remove an approved recipe from multiple collections, so that one recipe can be organized in several ways.
61. As a guest, I want to browse and search public collections by collection name and sort them by recent update, so that I can discover other members’ recipe curation without an account.
62. As a visitor, I want public collections to show their owner’s display name but no broader profile, likes, follows, or comments, so that collections are shareable without creating a social network.
63. As a member, I want public collections to contain only approved public recipes, so that collections never expose Pending, Rejected, withdrawn, or private variation content.
64. As a member with a private collection containing a recipe that becomes unpublished, I want to see an unavailable placeholder that returns if the recipe is republished, so that my personal curation is preserved.
65. As a member, I want an in-app notice when a recipe I saved in any collection receives a Substantial revision, so that public or private collection membership keeps me informed.

### Reviews and reports

66. As a member, I want to submit one required 1–5 rating and optional written feedback per approved recipe, so that I can share concise or detailed community feedback.
67. As a recipe creator, I want to be prevented from reviewing my own recipe, so that ratings reflect feedback from other members.
68. As a member, I want to edit or delete my own review, so that I can correct or withdraw my feedback.
69. As a visitor, I want to see public written reviews, reviewer display names, a one-decimal average, and an eligible rating count, so that I can assess community experience.
70. As a member, I want to report a public recipe or review with a reason, so that I can raise concerns without moderating content myself.
71. As a member, I want report reasons to include Inappropriate, Spam/unrelated, Inaccurate/misleading, or Other, with a note required for Other, so that reports provide actionable context.
72. As an Admin, I want reports to enter a private queue without automatically hiding the reported item, so that I can review context before acting.
73. As an Admin, I want to dismiss a report or hide/remove a confirmed problematic review, so that the queue has a clear outcome.
74. As a visitor, I want hidden or removed reviews to stop contributing to the average and count, so that public ratings reflect only eligible visible feedback.
75. As an Admin, I want to dismiss a recipe report or unpublish a confirmed problematic recipe with a reason visible to its creator, so that post-publication issues have a clear resolution.
76. As a member reporting content, I want an in-app notice when my report is resolved, so that I know it was reviewed.
77. As the author of content acted on after a report, I want an in-app notice with the Admin’s explanation, so that I understand what happened.

### Account deletion

78. As a member, I want full account deletion to be the default option, so that the privacy-preserving choice is clear.
79. As a member choosing full deletion, I want my personal data, collections, private variations, pending/rejected submissions, approved recipes, and reviews/ratings deleted, so that all of my personal contributions are removed.
80. As a member, I want an explicit alternative to retain my approved public recipes under “Former member” attribution, so that useful public contributions can remain if I choose.
81. As a member choosing recipe retention, I want my personal account data, collections, variations, pending/rejected submissions, and reviews/ratings deleted, so that retained recipes do not keep my account or feedback.
82. As a member, I want the consequences of either deletion choice explained before a final confirmation, so that permanent deletion is informed and intentional.

## Implementation Decisions

- Treat this as a greenfield Flask application backed by MySQL. Use a single Matcha Studio domain vocabulary aligned with the project glossary and accepted ADRs.
- Use a single Admin role. The initial Admin is designated during setup; existing Admins can grant or revoke other Admins, but cannot revoke themselves or the last Admin.
- Model members, curated/community recipes, ingredient lines, controlled tags, recipe submissions/revisions, reviews, reports, private variations, collections, notifications, and conversion references as related domain records.
- Community recipes follow this lifecycle: Draft → Pending → Approved or Rejected. Pending content is frozen; its creator can withdraw it to Draft. Rejected content can be revised and resubmitted. Approved recipe edits are Draft revisions; the current approved version remains public until the revision is approved.
- Require Admin-selected rejection reasons: Missing information, Incorrect instructions, Duplicate recipe, Inappropriate content, Invalid ingredients, or Other. Other requires a written explanation. Creators can see the reason.
- Admins classify approved revisions as Minor or Substantial. Minor changes cover title, typo, tag, and small metadata corrections; Substantial changes cover ingredients, quantities, serving yield, and preparation steps. Reviews remain attached across revisions. Approved Substantial revisions display an update notice and send in-app notices to previous reviewers and users who saved the recipe in any collection.
- Recipes require a title, ingredient lines, preparation steps, preparation time, serving yield, and at least one controlled tag. Ingredient names are free text; quantities are positive numeric values; units are selected from metric/US cooking units or Other with a custom label.
- Distinguish dry matcha powder, prepared matcha liquid, and preparation water. Water is its own ingredient line. Creators may enter ingredients using familiar measurement units, with grams preferred for dry matcha powder. The application must preserve the original quantities and units entered by the creator. Gram equivalents should be displayed only when a reliable, ingredient-specific conversion is available. If a conversion is unavailable, the original measurement must remain displayed without attempting to estimate a gram equivalent.
- Preserve original ingredient quantities and units. A display-only grams view converts mass units using standard conversions and volume/count units only when an Admin-managed ingredient/alias factor is available. Unsupported values remain in their original units. Use 1 tsp = 5 mL, 1 tbsp = 15 mL, 1 US cup = 240 mL, and approximately 1 g/mL for water. Display converted grams to one decimal place without mutating saved recipes or variations.
- Offer a controlled initial tag list of Seasonal, Classic, Iced, Hot, Fruity, Creamy, and Sweet. Members choose one or more tags; Admins manage the list and may correct tags during approval. Seasonal is manually assigned and does not rotate by calendar. Hot and Iced may both be used only when recipe instructions support both.
- Provide public search across recipe titles and ingredient names; filters for tags, maximum preparation time, and minimum average rating; and sorting by first publication date, highest-rated, shortest prep time, or title. Multiple selected tags use AND behavior; unrated recipes follow rated recipes in highest-rated order.
- Save a private variation as an independent snapshot referencing its approved source. Members can save multiple optionally named variations, add/remove/swap/adjust ingredients, change serving yield with proportional ingredient scaling, and retain the original preparation steps. Source changes or withdrawal do not alter the snapshot. A variation can be copied into a separate community Draft for moderation.
- Give each member an always-present Favorites collection that can be renamed, cleared, and toggled public/private but not deleted. Additional collections can be created, renamed, edited, and deleted; they default to private. Public collections are guest-accessible, searchable by name, sorted by recent update, attributed by display name, and have no likes/follows/comments or public profile. Collections contain approved public recipes only.
- When a recipe is unpublished, hide it from public collection views while keeping an unavailable placeholder in private collections; restore visibility if the recipe is republished. Standalone creator withdrawal requires Admin review and archives the recipe/history if approved.
- Use email/password authentication with unique email and display name, verified email, email-based password recovery, and member self-service changes to display name, email, and password. Email remains private. There are no public user profile pages.
- Allow one editable/deletable review per member per approved recipe: required 1–5 rating, optional written text, no creator self-review. Show public display names, average to one decimal, and eligible rating count. Hidden/removed reviews and reviews deleted during account deletion do not contribute to ratings.
- When an account is deleted, remove reports filed by that Member. Reports about the Member's content may be retained when needed for moderation records, but must not retain or expose the deleted Member's personal information.
- Restrict reports to logged-in members, one active report per member/item. Use Inappropriate, Spam/unrelated, Inaccurate/misleading, or Other reasons; Other requires a note. Reports are private and do not automatically hide content. Admins can dismiss reports, hide/remove reviews, or unpublish recipes with a reason visible to the creator. Removed reviews are excluded from ratings. Notify the reporter in-app whenever a report is dismissed or resolved. When an Admin takes moderation action, notify the affected recipe or review author in-app with the Admin's explanation. Never expose the reporter's identity to the affected author.
- Provide two permanent account-deletion choices, with full deletion as the default. Full deletion removes personal data, all collections and variations, pending/rejected submissions, approved recipes, and reviews/ratings. The alternative retains approved public recipes with only "Former member" as the creator attribution. Retained recipes must not expose or link to the deleted Member's former display name, email address, account, or profile information. All other personal data, collections, variations, pending/rejected submissions, and reviews/ratings are removed. Explain consequences before final confirmation.
- Seed six curated recipes at launch: three winter-seasonal and three Classic/year-round. Recipes are text-based; image uploads are deferred.
- Use a sage-green, cream, and neutral café-inspired visual design.

## Testing Decisions

- The repo currently has no application source, tests, or test harness, so there is no existing test prior art to extend.
- Prefer tests of observable behavior over assertions about internal helpers or implementation structure.
- Use browser-based acceptance tests for representative user journeys through the actual application, including guest discovery and a Member-to-Admin recipe submission/decision flow.
- Use Flask test-client integration tests backed by an isolated MySQL database for state-rich behavior and persisted outcomes: recipe lifecycle and revisions, public/private visibility, conversion fallback, variations, collections, reviews/reports, and account deletion.
- Cover deterministic conversion edge cases at the highest practical app boundary; use lower-level tests only where they materially improve confidence and cannot be expressed clearly through an application request.
- Verify access control and privacy through external behavior: guests cannot access member actions; members cannot see another member’s private variations/collections; Admin-only actions reject non-Admin members; email and account details are not public.
- Include validation scenarios for missing recipe fields, non-positive quantities, invalid or unsupported units, invalid tag combinations, incomplete Other reasons, duplicate reviews, and unauthorized state transitions.
- Verify consequential state changes through both responses and resulting database-visible state, including rejection feedback, revision notifications, report actions, rating recalculation, and both account-deletion choices.

## Out of Scope

- Matcha food or dessert recipes; the catalog is limited to beverages.
- Recipe image uploads or image moderation.
- Social sign-in providers, public user profiles, collection likes/follows/comments, and public sharing of private variations.
- Creating private drinks from scratch; new recipes use the moderated community-recipe flow.
- Automatic calendar-based Seasonal rotation or user-created free-form tags.
- Email notifications for recipe revisions or reports; those notices are in-app. Email is used for verification and password recovery.
- Automatic or guessed ingredient conversions when no reliable factor exists.
- Self-reviews, immediate unmoderated community publication, and automatic removal when a report is filed.
- Deleting the default Favorites collection.

## Further Notes

- This PRD describes the first application implementation; the repository currently contains product documentation but no application code or test suite.
- The project glossary and accepted ADRs define canonical terms and decisions for recipe moderation/revisions, private variation snapshots, original measurement preservation, and account deletion.
- The local issue tracker stores this PRD as Markdown and marks it `ready-for-agent`.
