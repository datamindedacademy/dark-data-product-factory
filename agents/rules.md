# The city's rules

These rules come from the people who own the data. They apply whenever a request uses the word,
also when the request does not mention the rule. When a spec or one of its assumptions differs
from a rule, the rule wins.

## Place and neighbourhood

- **Leuven** is the whole municipality (REFNIS 24062): Leuven, Heverlee, Kessel-Lo, Wilsele and
  Wijgmaal. Do not limit it to the centre or the area inside the ring.
- **Inside the ring (binnen de ring, R23)** is every sector of deelgemeente Leuven (code
  `24062A…`) except two that lie outside it: Leuven Station (`24062A17-`, sectors up to 2024) and
  Kareelveld / Galgeberg (`24062A61-` up to 2024, `24062A61K` from 2025). Every sector of Kessel-Lo,
  Heverlee, Wilsele and Wijgmaal is outside the ring. `24062ZZZZ` cannot be placed, so it is in
  neither group. This holds for both the 2022–2024 and the 2025 sector codes.
- **Neighbourhood (buurt, wijk)** is a Statbel statistical sector (`CD_SECTOR`). It is not a
  district (deelgemeente) and not a postcode.
- **Sectors ending in `ZZZZ`** (`24062ZZZZ`, "niet te lokaliseren") are people Statbel could not
  place. Keep them in the city total. Leave them out of every ranking or list of neighbourhoods.
- **Minimum size for rankings:** a neighbourhood ranking (fastest growth, densest, largest) only
  includes sectors with at least 500 residents. When it compares years, the sector needs 500
  residents in the first year. The minimum does not apply to the city total or to one named
  neighbourhood.
- **The 2025 sector redraw:** Statbel redrew the sectors in 2025 with new codes and names
  (`auto_huishoudens_2025` uses them). They do not join to the sectors of 2022 to 2024. Compare 2025
  with an earlier year for the whole city only, never per sector.

## Residents

- **Residents (inwoners, mensen die hier wonen)** = the Statbel figure (`bevolking_<year>.TOTAL`)
  plus one per student room. This applies to the city, to a neighbourhood and to growth figures.
- **Student rooms** are in `koten`. Add 1 per row with `type = 'kamer'`. Add 0 for
  `type = 'studio'`: studio tenants register in Leuven, so Statbel already counts them.
  Example: Statbel gives Van Even 657, plus 1,129 rooms, is 1,786 residents.
- **A room counts on 1 January of year Y** when `geregistreerd_sinds < Y` and `stopgezet_in` is
  empty or `>= Y`. For 1 January 2024: registered 2019 and never stopped counts. Registered 2019 and
  stopped 2024 counts. Registered 2019 and stopped 2023 does not count. Registered 2024 does not
  count yet.
- **Latest population** is 1 January 2024 (`bevolking_2024`).
- In the `bevolking` files the area is in hm² with a decimal comma, so it loads as text
  (1 km² = 100 hm²).

## Days, time and weather

- **Time zone:** the times in `parking_bezetting.tijdstip` and `telraam_uren.date` are UTC without
  saying so. Convert them to local time (Europe/Brussels: +1 h in winter, +2 h in summer) before
  you take dates, weekdays or hours.
- **Working day (werkdag, gewone werkdag)** is Monday to Friday, excluding public holidays.
  - Public holidays 2025: 1 Jan, 21 Apr, 1 May, 29 May, 9 Jun, 21 Jul, 15 Aug, 1 Nov, 11 Nov, 25 Dec.
  - Public holidays 2024: 1 Jan, 1 Apr, 1 May, 9 May, 20 May, 21 Jul, 15 Aug, 1 Nov, 11 Nov, 25 Dec.
- **Rain** comes from `weer.neerslag_mm`. Rainy day: 1 mm or more. Dry day: 0 mm. A day between
  0 and 1 mm is neither: leave it out of both groups.

## Reports to the city (meldingen)

- **Resident reports** exclude `kanaal = 'wijkploeg'`. That channel is the city's own crew that
  logs its own rounds.
- **Duplicates:** a report is a duplicate when it has the same `categorie` and the same
  `CD_SECTOR` as an earlier resident report, at most 3 days after it. Only the first report
  counts.
- **Resolution time** (`gemeld_op` to `opgelost_op`) is in working days: Monday to Friday, no
  public holidays, and also not 11 July, because the crews are off. The day of the report does not
  count, the day of the solution does. Example: reported Wed 9 July 2025, solved Tue 15 July 2025,
  is 3 working days (Thu 10, Mon 14, Tue 15).

## Parking

- **Occupancy** = 1 − `vrije_plaatsen` / capacity. `vrije_plaatsen` is free places, not cars.
- **Capacity** is the capacity valid on that day, from `parking_capaciteit`: the row with the
  latest `geldig_vanaf` on or before the date. Do not use `parkings.capaciteit`: it is today's
  capacity only. Ladeuze lost places to works in 2025.
- **Full (vol)** is an occupancy of 95% or more, the same as the signs on the ring road.
- **Dead feed:** when `vrije_plaatsen` of one parking stays the same for more than 6 hours in a
  row, the sensor is stuck. Leave out every hour of that run, not only the hours after the sixth.

## Telraam traffic counts

- `telraam_uren` has one row per segment per hour. `telraam_segmenten` gives the street
  (`straat`) and the district (`deelgemeente`) of each segment.
- **Uptime:** leave out every hour with `uptime < 0.5`. Telraam already scales the counts for
  uptime: never scale them again.
- **Dark hours:** in the dark the camera cannot tell a bike from a car, so that traffic is in
  `night`. Do not move `night` into `bike` or `car`.
- **Time windows:** for a window such as 07:00 to 19:00, a day counts only when every hour of the
  window counts. Leave out a day with a missing or left-out hour. Never fill a gap with 0.

## Answers to residents

Give one number per answer, the one that matches the question, and say what was counted.
