-- No crew report, and no two counted reports of the same category and sector within 3 days.
select report_id, 'crew report' as problem
from {{ ref('fct_resident_reports') }}
where channel = 'wijkploeg'

union all

select later.report_id, 'repeat within 3 days of ' || earlier.report_id
from {{ ref('fct_resident_reports') }} as later
inner join {{ ref('fct_resident_reports') }} as earlier
    on earlier.category = later.category
    and earlier.sector_code = later.sector_code
    and earlier.report_id <> later.report_id
    and (earlier.reported_on, earlier.report_id) < (later.reported_on, later.report_id)
    and later.reported_on - earlier.reported_on <= 3
