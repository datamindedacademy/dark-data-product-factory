-- One row per Telraam counter per hour, in local time, with its street, deelgemeente and day rules.
-- is_valid: uptime of 0.5 or more. Leave invalid hours out of every sum, mean and share.
-- For counts per day over a window of hours, use the macro telraam_complete_days(hour_from, hour_to):
-- it applies the complete-day rule. A share over a period without hours uses every valid hour.
select
    hours.segment_id,
    segments.street,
    segments.deelgemeente,
    hours.hour_utc,
    hours.hour_local,
    hours.local_date,
    hours.local_hour,
    hours.uptime,
    hours.is_valid,
    hours.bike,
    hours.car,
    hours.heavy,
    hours.pedestrian,
    dates.is_working_day,
    dates.rain_class
from {{ ref('stg_telraam_hours') }} as hours
inner join {{ ref('stg_telraam_segments') }} as segments using (segment_id)
inner join {{ ref('dim_date') }} as dates on dates.calendar_date = hours.local_date
