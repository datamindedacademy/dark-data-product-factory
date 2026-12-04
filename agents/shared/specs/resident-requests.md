# Answering resident requests

Owner: Bram Wouters, City data team

Applies when: scoping “Leuven”, choosing filters for a published statistic, or deciding what single number to return.

Context: Kessel-Lo was omitted from “cycling to work”; working-day and rain definitions were corrected; multiple footnoted numbers confused the caller.

## Definitions

- **Leuven**: the **full municipality** — including Kessel-Lo, Heverlee, Wilsele, Wijgmaal, and other sub-municipalities — not “inside the ring” only.
- **Working day** for mobility-style averages: see [calendars.md](calendars.md) (Mon–Fri, exclude 2025 public holidays listed there).

## Rules

- Scope geographic aggregates to the **entire municipality** unless the resident explicitly asks for a sub-area.
- For averages over “normal” days, **exclude public holidays** — on a public holiday the city behaves like a Sunday.
- For rain impact, use [calendars.md](calendars.md) rainy/dry rules (≥ 1 mm / 0 mm).
- Publish **one number** when answering residents: if several definitions are valid, choose the one that **matches what they asked** and **state what you counted** (assumptions / footnote in the spec or product).
- **What a question means** is owned by the data officer — interpret the request before picking definitions.

## Edge cases

- Sending three numbers with footnotes led the resident to ask “which one is it?” — prefer one clear answer with explicit scope.
- Bram owns interpretation; mobility, housing, and Telraam own their domain terms when those domains apply.

## See also

- [calendars.md](calendars.md) — working days, 2025 holidays, rain thresholds
- [neighborhoods-residents.md](neighborhoods-residents.md) — residents and sectors
- [telraam.md](telraam.md) — street-level traffic when the question is about a counter