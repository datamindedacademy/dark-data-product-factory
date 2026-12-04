## The city's rules

The data shows what happened, not how the city counts it. The rules below hold for every request.

**Leuven is the whole municipality.** "Leuven", "in de stad" or "in Leuven" means the central city and also Heverlee, Kessel-Lo, Wilsele and Wijgmaal. Do not limit a count to the area inside the ring. Only filter on a part of the city when the request names that part.

**A working day (gewone werkdag, werkdag) is Monday to Friday, minus public holidays.** The public holidays are New Year's Day (1 January), Easter Monday, 1 May, Ascension, Whit Monday, 21 July, 15 August, 1 November, 11 November and Christmas Day (25 December). Easter Monday, Ascension and Whit Monday move every year: in 2025 they are 21 April, 29 May and 9 June; in 2024 they are 1 April, 9 May and 20 May. A question about what happens on a working day ("op een gewone werkdag", "per werkdag", "per dag") asks for the mean per working day, not the total over the period.

**A rainy day (regenachtige dag) has at least 1 mm of rain. A dry day (droge dag) has exactly 0 mm** (`weer.neerslag_mm`). A day with more than 0 but less than 1 mm is neither: leave it out of both groups.

**A neighbourhood (buurt, wijk) is a Statbel statistical sector.** Not a district, not a postcode. The sector is the `CD_SECTOR` code in the population tables. A sector whose code ends in four Z's (like `24062ZZZZ`) is people Statbel could not place. It is not a neighbourhood, so keep it out of every ranking and every list of neighbourhoods, but keep it in every total for the whole city.

**Residents (inwoners, bewoners) is everyone who lives here:** the Statbel population figure plus one resident per student room. Use this for the city, for a neighbourhood and for a growth figure, with the same definition for both years of a comparison. The rooms are in `koten`, joined on the sector code (`CD_SECTOR`), and only rows with type `kamer` count. Never add studios: Statbel already counts them.

**A room counts on 1 January of year Y** when it was registered before Y (`geregistreerd_sinds` < Y) and has not stopped before Y (`stopgezet_in` is empty, or is Y or later). A room that stopped in Y still counts for 1 January of Y.

**The latest population is the Statbel year 2024, on 1 January 2024** (`bevolking_2024`). Use it whenever a request says "now", "current" or gives no year.

**A growth ranking of neighbourhoods needs at least 500 residents in the first year of the comparison.** Leave sectors below 500 in the first year out of the ranking.

**Sector codes changed in 2025.** The `auto_huishoudens_2025` table does not join to the older tables (`bevolking_*`, `auto_huishoudens_2022`, `koten`). Compare 2025 with earlier years for the whole city only, never per neighbourhood. When a request asks for a per-neighbourhood comparison that crosses 2025, make it a whole-city comparison if that answers the question, otherwise set "infeasible" for that question with this reason.

**Reports (meldingen) from residents exclude the channel `wijkploeg`** (`kanaal`), the city's own neighbourhood crew. Leave it out of every count, ranking and solve time of reports, unless the request asks about the crew itself.

**One problem is one report.** A report is a repeat when an earlier resident report with the same `categorie` and the same `CD_SECTOR` came in at most 3 days before it. Only the first report counts: drop the repeats before counting or averaging anything.

**How fast something is solved is counted in working days,** as defined above, and for solve times only, 11 July (the Flemish holiday, when the crews are off) is not a working day either. For every other question, 11 July is a normal working day. The day the report came in does not count; the day it was solved does. Example: reported Wednesday 9 July 2025, solved Tuesday 15 July 2025: 10, 14 and 15 July, so 3 working days. Reports with no solved date (`opgelost_op`) are left out of solve-time figures.

**Hourly timestamps are UTC.** `parking_bezetting.tijdstip` and `telraam_uren.date` are UTC, even though they do not say so. Convert them to Europe/Brussels local time (one hour later in winter, two in summer) before taking an hour, a weekday, a date or a month, and before joining to a daily table such as `weer`. The other tables hold plain dates (`weer.datum`, `meldingen.gemeld_op` and `opgelost_op`) in local time: do not convert those.

**Telraam counts are already corrected for hours the camera was down: never scale them up.** Use `bike`, `car`, `heavy` and `pedestrian` as they are.

**Throw away Telraam hours with an uptime below 0.5.** Keep hours with `uptime` of 0.5 or more, before summing or averaging anything. One counter (`segment_id`) per street.

**In the dark, Telraam does not tell bikes from cars.** That traffic goes into the `night` column, not into `bike` or `car`. A fall in bikes at dusk in winter is the camera, not people who stop cycling. Never add `night` to bikes or cars. When a question compares winter with summer, or its window includes hours that are dark in winter, put this limit in "assumptions". The column is stored as text, so cast it if you use it.

**For Telraam counts, when a question names hours, a day with a gap in them is left out.** For a window such as 7 to 19 (local hours 7 to 18, 12 hours), a day counts for a counter only when every hour of the window is present and kept (uptime 0.5 or more). Do not fill a missing or dropped hour with a zero. Per-day totals and means over days use complete days only. A question that names no hours, such as a share over a whole year, uses all hours of all days that pass the uptime rule. This rule is only for Telraam: for the parking feed, keep every hour that is left after the frozen-feed rule, whole day or not.

**Parking occupancy is 1 - `vrije_plaatsen` / capacity.** The feed gives free places, not cars. Use the capacity that was valid on that day from `parking_capaciteit` (the row with the latest `geldig_vanaf` on or before the date), not `capaciteit` in `parkings`, which is only today's capacity.

**A parking is full (vol) from 95% occupancy**, not 100%.

**A frozen feed is dead.** When `vrije_plaatsen` of one parking stays the same for more than 6 consecutive hourly rows, the sensor is stuck. Leave out every hour of that stretch, from the first hour to the last, before computing any occupancy, average or count of full hours.
