with department_totals as (
    select
        month,
        currency,
        sum(total_spending) as total_spending
    from {{ ref('monthly_department_spending') }}
    group by month, currency
),

monthly_totals as (
    select
        month,
        currency,
        total_spending
    from {{ ref('monthly_spending') }}
)

select
    coalesce(m.month, d.month) as month,
    coalesce(m.currency, d.currency) as currency,
    m.total_spending as monthly_total,
    d.total_spending as department_total
from monthly_totals m
full outer join department_totals d
    on m.month = d.month
    and m.currency = d.currency
where m.month is null
    or d.month is null
    or m.total_spending is distinct from d.total_spending