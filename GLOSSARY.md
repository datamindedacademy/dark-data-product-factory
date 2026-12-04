# Dark data factory (Leuven)

Capstone vocabulary for resident questions answered from city CSVs and stakeholder specs in `specs/`.

## Language

**Gewone werkdag**:
Monday through Friday excluding Belgian public holidays for the year in scope (mobility averages).
_Avoid_: working day when you mean crew SLA days.

**Valid Telraam day** (fixed hourly window):
A calendar day where every hour in the window is present and each has uptime at least one half;
partial days are excluded, not zero-filled.
_Avoid_: counting a day when one bucket is missing.

**Droge dag / regendag**:
Dry day is 0 mm precipitation; rainy day is at least 1 mm (Weather Institute rule). Days between
those thresholds are in-between and stay out of dry/rain comparisons unless the question asks otherwise.
_Avoid_: “a bit of rain” as rainy.

**Vol** (parking):
Parking full at occupancy at least 95 percent — see `specs/parking.md`.
_Avoid_: 100% full.

**Buurt**:
Statbel statistical sector, not a district or postcode — see `specs/neighborhoods-residents.md`.