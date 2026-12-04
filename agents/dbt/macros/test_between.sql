{% test between(model, column_name, min_value=none, max_value=none) %}
{#- Fails for every non-null value below min_value or above max_value (both included as valid). -#}
select {{ column_name }}
from {{ model }}
where {{ column_name }} is not null
  and (
    {% if min_value is not none %}{{ column_name }} < {{ min_value }}{% else %}false{% endif %}
    or {% if max_value is not none %}{{ column_name }} > {{ max_value }}{% else %}false{% endif %}
  )
{% endtest %}
