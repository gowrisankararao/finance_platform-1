select
    to_char(date::date, 'YYYY-MM') as month,
    department,
    currency,
    count(*) as transaction_count,
    sum(amount) as total_spending
from {{ source('finance', 'expenses') }}
group by 1, 2, 3
