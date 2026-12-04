{% test non_negative(model, column_name) %}
-- Fails on a negative value; an empty value passes (e.g. a Telraam hour in daylight has no night count).
select * from {{ model }} where {{ column_name }} < 0
{% endtest %}
