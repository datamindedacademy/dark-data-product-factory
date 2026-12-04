{% test not_before(model, column_name, other) %}
-- Fails when the column is earlier than the other column (a report solved before it came in).
select * from {{ model }} where {{ column_name }} < {{ other }}
{% endtest %}
