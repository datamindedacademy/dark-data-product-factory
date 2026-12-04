# Capstone interviews: stakeholder context

Source: Google Drive folder "Capstone interviews" (6 videos, about 1.5 to 2.6 minutes each, slide presentations with voice-over). There were no transcripts or documents in the folder. Everything below comes from the videos. Points marked *(inferred)* are not said out loud.

## Overview

| Stakeholder | Role | Videos | Main subject |
|---|---|---|---|
| Bram Wouters | City data officer, City of Leuven | 1, 2, 3 | Definitions for residents, neighbourhoods, working days, weather, reports, and answering residents' questions |
| Ilse Maes | Mobility department, parking data | 4 | Parking occupancy feed: time zone, capacity, the "full" threshold, stuck sensors |
| Sara Janssens | Housing, keeps the city's register of student rooms | 5 | Counting the people who actually live somewhere: Statbel plus student rooms, and when a room counts |
| Koen De Smet | Telraam volunteer (resident, helps neighbours) | 6 | Reading Telraam traffic counter data correctly |

Cross-links: Bram defines **residents** as "the Statbel figure plus the students in rooms, the way Sarah counts them". That is Sara Janssens's method. Bram, Ilse and Koen all hit the same **UTC versus local time** or **working day/holiday** issues. Bram and Sara both use **statistical sectors / Statbel** as their base.

---

## 1. Bram Wouters, city data officer (City of Leuven)

**Who:** The city's data officer. Residents send in questions and his team answers them. He owns the meaning of the terms: "What a question means is mine." "Residents and neighbourhoods are my terms." He reports to the city council and makes a yearly list for the mayor.

### Video 1: "Kessel-Lo called"
**Story:** Last spring the city published how many people cycle to work in Leuven. At 08:30 the next morning a man from Kessel-Lo called: *"So Kessel-Lo doesn't count?"* It took three tries to get it right.
1. **Geography:** They had only counted inside the ring. Leuven is the **whole municipality**: Leuven, Heverlee, Kessel-Lo, Wilsele and Wijgmaal.
2. **Working day:** A colleague pointed out that Easter Monday was in the "normal working day" average: *"On a public holiday, the city looks like a Sunday."* A **working day is Monday to Friday, excluding public holidays.**
   - Public holidays in 2025: 1 Jan (New Year), 21 Apr (Easter Monday), 1 May, 29 May (Ascension), 9 Jun (Whit Monday), 21 Jul, 15 Aug, 1 Nov, 11 Nov, 25 Dec.
3. **Rain:** The man wanted to know whether rain makes a difference. They had called a day with a few drops "rainy". The weather institute's definition:
   - **Rainy:** 1 mm or more.
   - **Dry:** 0 mm.
   - **In between:** neither.

**Outcome and rule:** They first sent him **three numbers with footnotes**, and he called back: *"Which one is it?"* Now the rule is to **give one number. If unsure, pick the one that matches what the person asked, and say what you counted.** "The man from Kessel-Lo still calls. Now I pick up."

### Video 2: "The neighbourhood that grew 300 percent"
**Story:** Every year the mayor gets a list of the fastest-growing neighbourhoods. Two years ago, number one had grown by +300% because a family of six moved into a sector with 2 residents (2 became 8). The mayor wanted to visit, but didn't.

**Rules that came out of it:**
- **Minimum size:** the neighbourhood monitor only shows neighbourhoods with **at least 500 residents**. When comparing years, the sector needs **500 in the first year**. On screen: "2,340 shown", "512 shown", "2 hidden".
- **Neighbourhood = statistical sector** as Statbel counts it. It is **not a district and not a postcode**.
- **Sector codes ending in `ZZZZ`:** these are people Statbel couldn't place. Nobody lives "there". They are **out of rankings** but **in the city total**. That code was number two on the list.
- **Residents = everyone who lives here = Statbel figure + students in rooms** (counted Sara's way). This applies always: for the city, for a neighbourhood, and for growth figures.
- **Latest population = latest Statbel year: 1 January 2024.**
- **2025 sector redraw:** Statbel redrew the sectors in 2025 with new codes and names. The 2025 sector file *(the word is partly inaudible, likely the map or shape file)* does not join to older years. Old sectors cover 2022 to 2024. **Compare 2025 with earlier years for the whole city only, not at sector level.**

**Quotes:** "Residents and neighbourhoods are my terms, so this one was on me." "The mayor still gets the list. It's shorter now, and number one has more than eight people."

### Video 3: "The sweeper who reported himself"
**Story:** Last year's litter figures looked great, with more reports than ever, solved faster than ever, and a slide was ready for the city council. Then a colleague asked: *"Who is reporting all that litter?"*

**Rules:**
- **Channel `wijkploeg`** is the city's own neighbourhood crew logging its own rounds: a sweeper cleans a street and writes it down. **That is the city's own work, not a resident's report**, so exclude it from resident reports. "Our best reporter was on our own payroll."
- **Duplicates:** a broken lamp can get five reports from neighbours by the next evening. That is one problem, not five. A report is a duplicate when it has the **same category**, the **same neighbourhood (statistical sector)**, and comes **at most 3 days after an earlier resident report**. **Only the first report counts.**
- **Resolution time in working days:** Monday to Friday, no public holidays, and **for the crews also not 11 July** (the Flemish holiday; not a public holiday, but crews are off). **The day the report came in does not count.**
  - Example from July 2025: reported Wed 9, solved Tue 15. The dashboard said 4 days; correct is **3**. Thu 10 is 1, Fri 11 is off, Sat and Sun don't count, Mon 14 is 2, Tue 15 (solved) is 3. This cost him a call from the crew chief: *"Three. We don't work on the 11th."*

**Quotes:** "The reports people send us are mine too. My slide for the council got a lot less impressive. But it was true."

**Bram's needs and goals:** figures for the council and mayor that are honest and defensible; consistent definitions across all outputs; one clear answer per resident question, with what was counted stated.

---

## 2. Ilse Maes, mobility department (parking data)

**Who:** Looks after the parking data at the mobility department. Every parking sends the city a number every hour. The places she mentions are the Bruul, Parking Ladeuze and the ring road, which points to Leuven *(inferred)*.

### Video 4: "The sign said full"
**Story:** On a Monday, a shop owner on the Bruul sent an angry email. The city website said Parking Ladeuze was **half empty last Saturday at 15:00**, but the sign on the ring road said **FULL**, and his customers drove home. *"Which one of you is lying?"* Both were the city's. She went through the feed and found **three mistakes, all ours**.

1. **Time zone:** the feed runs in **UTC and doesn't say so**. The value shown for 15:00 was really measured at **16:00 local time in winter, 17:00 in summer**, when shoppers were already leaving. Convert UTC to local time.
2. **Occupancy:** the feed gives **free places, not cars inside**.
   - **occupancy = 1 − free places / capacity of that day**
   - Use the **capacity history**, not the parkings table, which only holds today's capacity. Ladeuze lost **two floors to works for a few months**, so the closed floors had been counted as free.
3. **Full means 95% or more**, like the sign, not 100%. At that point people start driving around.

**Stuck sensor:** a month later Ladeuze looked full all night on a Tuesday. The sensor was stuck. **If the number doesn't change for more than 6 hours in a row, the feed is dead: drop every hour of that stretch, not just the end.** On screen, a stuck stretch runs from 00h to 06h.

**Outcome:** she wrote back that he was right: "The sign was right, and our website was wrong three times."

**Needs and goals:** the website's parking history should match reality and the street signs, and shop owners and visitors should be able to trust the published figures.

---

## 3. Sara Janssens, housing (student rooms)

**Who:** Keeps the **city's register of student housing**, so she knows where the students live in Leuven.

### Video 5: "The street with too few people"
**Story:** Two years ago a city councillor asked why the bins in the **Van Evenstraat** are always full: *"Hardly anyone lives there. Look at the numbers."* Statbel gives the neighbourhood **Van Even 657 residents**, which is almost empty for central Leuven. Sara took her there on a Tuesday at 23:00: every window lit, music, the smell of pasta, bikes on every railing. *"Okay, who are all these people?"* Students.

**Rules:**
- **Rooms (kamers):** a student in a room keeps their **domicile at their parents'** (Limburg, West Flanders), so **Statbel doesn't count them**. They still live here all week: they fill the bins, take the bus, walk home at 3 in the morning. **Add 1 resident per room.**
- **Studios:** studio tenants mostly **register here**, so Statbel already has them. **Add 0. Adding studios counts them twice.**
- **Everyone who lives here = Statbel figure + one per room.** For Van Even, 657 + 1,129 rooms = **1,786**. That is more students than residents on paper, almost three times the official number.
- **When does a room count on 1 January of year Y?** When it was **registered before year Y** and **hasn't stopped**. Not stopped means **no stop year, or a stop year of Y or later**. For 1 January 2024:
  - registered 2019, never stopped: **counts**
  - registered 2019, stopped 2024: **counts** (it was there on 1 January)
  - registered 2019, stopped 2023: **doesn't count**
  - registered 2024: **doesn't count yet**

**Outcome:** the street got an extra bin round.

**Needs and goals:** population figures that reflect who actually lives somewhere and uses city services, so that services are planned and funded correctly.

---

## 4. Koen De Smet, Telraam volunteer

**Who:** A resident with his own Telraam counter who helps the neighbours with theirs. A Telraam is a small counter in a window that counts **bikes, cars and people walking past every hour**. The location is "our street" and "the city"; Leuven is likely, but he doesn't say so.

### Video 6: "Marie's spreadsheet"
**Story:** His neighbour **Marie** wants their street **closed to cars at school time**. One evening she came to his door with a year of her Telraam data, printed in colour: *"Koen, check it before I go to the city."* Over coffee he found four problems.

1. **Time zone:** her morning rush hour "started at 06:00". *"Nobody in this street is awake at six."* Telraam times are **UTC: add 1 hour in winter (07:00) and 2 in summer (08:00).**
2. **Scaling:** she had scaled the counts up for the hours the camera was down (for example uptime 0.8, 40 bikes, ×1.25), so she had twice as many bikes as expected. **Telraam already scales the counts, so never scale again.** **Drop any hour with an uptime below one half** (for example 0.4).
3. **Dark hours:** in winter, her bikes dropped at 17:00. It wasn't the cold: **in the dark the camera can't tell a bike from a car**, so that traffic goes in the **night** column, not in bikes or cars. On screen: 15:00 daylight, 14 bikes and 31 cars; 16:00 daylight, 11 bikes and 35 cars; 17:00 dark, 44 night; 18:00 dark, 38 night.
4. **Missing hours:** she had written a 0 for missing hours and kept the day. That makes an 11-hour day look quiet and pulls the average down. **For a time window (for example 07:00 to 19:00), a day only counts when every hour in it counts. A day with a gap is left out.**

**Outcome:** she redid the spreadsheet with "fewer colours, better numbers", and this time he found nothing left to correct.

**Needs and goals (Marie and Koen):** credible traffic evidence for the city to support closing the street to cars at school time.

---

## Consolidated rules across stakeholders

| Topic | Rule | Source |
|---|---|---|
| Geography: Leuven | The whole municipality (Leuven, Heverlee, Kessel-Lo, Wilsele, Wijgmaal), not just inside the ring | Bram |
| Neighbourhood | A Statbel statistical sector, not a district or postcode | Bram |
| Ranking minimum | At least 500 residents (in the first year when comparing years) | Bram |
| `ZZZZ` sectors | Out of rankings, in the city total | Bram |
| Residents | Statbel + 1 per student room, studios +0 | Bram, Sara |
| Latest population | Statbel, 1 January 2024 | Bram |
| Room active on 1 Jan Y | Registered before Y, and no stop year or stop year ≥ Y | Sara |
| Sector redraw 2025 | Compare 2025 with earlier years for the whole city only | Bram |
| Working day | Mon to Fri, excluding public holidays (2025 list above) | Bram |
| Crew resolution time | Working days, also excluding 11 July; the report day does not count | Bram |
| Rain | ≥1 mm rainy, 0 mm dry, in between neither | Bram |
| Resident reports | Exclude channel `wijkploeg` | Bram |
| Duplicate reports | Same category + sector, ≤3 days after an earlier resident report; only the first counts | Bram |
| Answers to residents | One number, matching the question, saying what was counted | Bram |
| Time stamps | Parking and Telraam feeds are UTC; convert to local (+1 winter, +2 summer) | Ilse, Koen |
| Parking occupancy | 1 − free / capacity of that day (from the capacity history) | Ilse |
| Parking full | ≥95% | Ilse |
| Dead parking feed | Unchanged for more than 6 hours in a row: drop the whole stretch | Ilse |
| Telraam scaling | Already scaled: never rescale; drop hours with uptime < 0.5 | Koen |
| Telraam dark hours | Traffic goes in "night", not bikes or cars | Koen |
| Telraam windows | A day counts only if every hour in the window counts | Koen |
