# Neighborhoods and residents

Owner: Bram Wouters, City data team

Applies when: neighborhood rankings, growth rates, population for city or sector, or comparing years across Statbel boundaries.

Context: a two-person sector showed 300% growth; four-Z codes are not neighborhoods; “residents” includes students in rooms.

## Definitions

- **Neighborhood** (*buurt*): a **Statbel statistical sector** — not a district, not a postcode.
- **Residents** (*bewoners*, city term): everyone who lives here = **Statbel population** plus **student rooms** counted per [student-rooms.md](student-rooms.md).
- **Latest population**: latest Statbel reference year (e.g. population on **1 January** of that year — **2024** in the source story).
- **Unplaced sector**: sector code ending in **four Z**s — people Statbel could not place; **not a neighborhood** for rankings.

## Rules

- **Growth / neighborhood monitor rankings**: include only sectors with **at least 500 residents in the first year** of the comparison.
- **Exclude four-Z sectors** from neighborhood rankings; still **include those people in city-wide totals**.
- For **residents** at city, neighborhood, or growth figures: use Statbel for that reference year **plus** rooms from the student register (see [student-rooms.md](student-rooms.md)).
- **Cross-year sector comparison**: after Statbel **redrew sectors in 2025** (new codes and names), **do not join** 2025 sector files to pre-2025 sector files at neighborhood level — compare **whole city only** across that boundary.

## Edge cases

- Small sectors produce extreme percentage growth; the 500-resident floor is on the **first year** of a year-over-year comparison.
- Studio tenants are already in Statbel — do not add them again when combining with rooms (see student-rooms spec).

## See also

- [student-rooms.md](student-rooms.md) — how rooms add to Statbel
- [citizen-reports.md](citizen-reports.md) — neighborhood for report deduplication (same sector definition)