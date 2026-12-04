-- One row per Telraam counter: its street and deelgemeente. One counter per street.
select
    segment_id,
    straat as street,
    deelgemeente
from {{ source('raw', 'telraam_segmenten') }}
