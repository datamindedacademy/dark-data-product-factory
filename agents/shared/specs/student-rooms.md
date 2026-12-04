# Student rooms (koten)

Owner: Sara Janssens, Housing

Applies when: “everyone who lives here” in student-heavy areas, room counts, or adding students not in Statbel.

Context: Van Evenstraat showed 657 Statbel residents but far more people at night — students keep domicile at parents’ homes; studios are already in Statbel.

## Definitions

- **Room** (*kamer*): an entry in the city’s **register of student housing**.
- **Everyone who lives here** (local population): **Statbel residents in the area + one person per counted room**.
- **Studio**: tenants usually register domicile locally — **already in Statbel**; do **not** add studio units on top of Statbel (avoids double counting).

## Rules

- Compute lived-in population as: **Statbel figure + 1 per eligible room** (not per studio on top of Statbel).
- A room **counts on 1 January of year Y** when:
  - it was **registered before year Y**, and
  - it has **not stopped** before that date — “not stopped” means **no stop year**, or **stop year ≥ Y**.
- Examples for **1 January 2024**:
  - Registered 2019, never stopped → **counts**.
  - Stopped in 2024 → **counts** (present on 1 Jan 2024).
  - Stopped in 2023 → **does not count**.
  - Registered in 2024 → **does not count** (not yet registered before the reference year).

## Edge cases

- Rooms closed years ago must not inflate totals — apply stop-year rules against the reference 1 January.
- City-wide “residents” in Bram’s terms also use this room rule — see [neighborhoods-residents.md](neighborhoods-residents.md).

## See also

- [neighborhoods-residents.md](neighborhoods-residents.md) — city definition of *bewoners*