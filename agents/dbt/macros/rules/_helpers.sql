{#- Helpers for the rule macros. -#}

{% macro rule(name, value) %}
    {#- The value a question asked for, or else the city's rule (the var of the same name). -#}
    {{ return(var(name) if value is none else value) }}
{% endmacro %}

{% macro is_city_rule(values) %}
    {#- True when every value is unset or equal to the city's rule: then a macro reuses the tested
        core model instead of computing the rule again. values: {var name: value passed}. -#}
    {% for name, value in values.items() %}
        {% if value is not none and value != var(name) %}{{ return(false) }}{% endif %}
    {% endfor %}
    {{ return(true) }}
{% endmacro %}

{% macro sql_list(values) %}
    {#- A list as the inside of a SQL IN (...): numbers as they are, text quoted. -#}
    {%- set items = [] -%}
    {%- for v in values -%}
        {%- do items.append(v if v is number else "'" ~ (v | replace("'", "''")) ~ "'") -%}
    {%- endfor -%}
    {{ return(items | join(', ')) }}
{% endmacro %}
