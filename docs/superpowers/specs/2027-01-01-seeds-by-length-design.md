# Seeds by session length

**Why.** The Quiet Garden should make long focus feel special. At present length has no effect on the plant.

## Goals
- Length is chosen first, then a seed from the group that suits it.
- Trees from long sessions stand visibly larger than the rest.

## Not goals
- No new plants, counts, scores, locks or messages about length. Nothing wilts.
- Past sessions are not moved to other trees.
- No new APK.

## Behaviour

| Length | Seeds (first one is the default) |
|---|---|
| 1 to 15 min | Jasmine, moss rose |
| 16 to 44 min | Golden apricot, kumquat, frangipani |
| 45 to 180 min | Flame tree, crape myrtle |

- On Seed and length, the length section comes above the seeds. Only the seeds of the current group are shown. Custom lengths follow the same bounds.
- The last seed chosen is remembered for each group. The existing choice is kept for the group it belongs to.
- A session started anywhere, widget included, uses the remembered seed for the current length.
- A resting seedling goes on growing if it suits the length. If the length moves to another group, that group's seed is used instead.
- Changing the length during a session affects only the next session.
- "Choose this seed again" keeps the current length if it suits the seed; otherwise it sets 10, 25 or 45 minutes.
- One finished session is still one flower or fruit, on the tree of the seed it was started with.
- In the garden, flame tree and crape myrtle are drawn larger than every other tree, in all years. Positions may shift so that every tree can be seen and tapped.

## Approaches
- **A. Grouped seeds and larger long trees: chosen.** Visible at a glance. Existing long trees look larger too.
- **B. Grouped seeds only.** Smallest change, but the long trees would not stand out.
- **New rare plants.** Rejected: more drawing, and close to collecting.

## Left to the builder
Exact sizes and positions, and how the remembered seeds are stored, provided that they sync and older saved data still loads.

## Checks
Boundaries 15/16 and 44/45; memory for each group; resting seedling; widget start; "Choose this seed again"; old sessions unmoved; one picture of a garden with all trees. Update the README's garden section.
