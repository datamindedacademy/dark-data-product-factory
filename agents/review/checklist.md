Check each of these for every answer. Only raise a finding when it changes the number.

## Time zone
- Are parking and Telraam timestamps converted from UTC to Europe/Brussels before extracting hours, dates or weekdays?
- Is the conversion correct: +1h in winter (CET), +2h in summer (CEST)?

## Telraam
- Are hours with uptime < 0.5 excluded?
- Are counts used as-is (not rescaled by uptime)?
- For a time window (e.g. 07:00–19:00): are only complete days included (every hour present after uptime filter)?
- Are dark-hour counts left in `night`, not moved to `bike` or `car`?

## Parking
- Is capacity from parking_capaciteit (latest geldig_vanaf ≤ date), not from parkings.capaciteit?
- Is occupancy computed as 1 − vrije_plaatsen / capacity?
- Is "full" defined as ≥ 95%?
- Are stuck sensor stretches (vrije_plaatsen unchanged > 6 consecutive hours) entirely removed?

## Residents
- Are student rooms (koten, type='kamer') added to Statbel totals? Studios add 0.
- Is the room-active rule correct: geregistreerd_sinds < Y and (stopgezet_in is null or ≥ Y)?
- Are ZZZZ sectors excluded from rankings but included in city totals?
- Is the 500-resident minimum applied for neighbourhood rankings?

## Working days
- Monday to Friday only?
- Public holidays excluded?
- For crew resolution time: 11 July and Leuven kermis also excluded?
- Report day does not count, solution day does?

## Meldingen
- Is kanaal='wijkploeg' excluded?
- Are duplicates removed (same category + sector + within 3 days)?

## Weather
- Rainy = neerslag_mm ≥ 1? Dry = 0? Between 0 and 1 excluded from both?

## Answer format
- Do the JSON keys match the issue exactly (spelling, language)?
- Is every question from the spec answered?
