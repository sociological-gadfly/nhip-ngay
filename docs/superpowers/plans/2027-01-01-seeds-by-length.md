# Seeds by session length: plan

**Goal:** length chooses the group of seeds, and trees from long sessions stand larger.
**Spec:** docs/superpowers/specs/2027-01-01-seeds-by-length-design.md
**Files:** `page/index.html`, `tests/seeds.py` (new), `README.md`; root `index.html` is made from the page when publishing.

**Names:** `BEDS` (three lists, first is the default), `bed(f)` gives 0, 1 or 2, `keepR(r,f)` gives `{r}` only if the seedling suits the length, `seedNow(f=lens().f)`, `setSeed(k)`. Seeds are remembered in `S.set.seeds`, keyed by group; the older `S.set.seed` is a fallback for its own group.

## Review focus
- Older saved data with only `seed`.
- A seedling at rest from another group, written by the page or the widget.
- A widget session whose length differs from the page's.
- Length changed while a session runs.
- A new year's garden with no long trees.

- [x] 1. Write `tests/seeds.py` for the spec's checks; see it fail.
- [x] 2. Add the rule and use it wherever a session starts, stops or changes length.
- [x] 3. Put length above seeds; show only the current group; "Choose this seed again" fixes the length.
- [x] 4. Enlarge the long trees in `SLOT`; check one picture with all eight.
- [ ] 5. README; compare the whole test suite with the baseline; publish.
