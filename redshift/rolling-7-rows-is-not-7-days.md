---
date: 2026-12-27
---

# A rolling 7 row window is not a 7 day window

I had a "revenue over the last 7 days" column written as a window over the
previous 6 rows. That is only right if every day has a row. Daily facts built
from orders skip days with no orders, so on sparse data the window quietly
reaches back 9 or 10 calendar days.

In Postgres or DuckDB I would reach for `RANGE BETWEEN INTERVAL '6 days'
PRECEDING AND CURRENT ROW`. Redshift does not have that: the frame clause for
aggregate window functions only takes the `ROWS` keyword. The fix that works
in Redshift and everywhere else is a self join on the date range, then a
plain group by.

```python
import duckdb

con = duckdb.connect()
con.execute("""
    create table daily as
    select * from (values
        (date '2026-12-01', 100), (date '2026-12-02', 100),
        (date '2026-12-05', 100), (date '2026-12-09', 100)
    ) t(order_date, revenue)
""")

by_rows = con.execute("""
    select order_date,
           sum(revenue) over (order by order_date
                              rows between 6 preceding and current row) as r7
    from daily order by order_date
""").fetchall()

by_days = con.execute("""
    select a.order_date, sum(b.revenue) as r7
    from daily a
    join daily b
      on b.order_date between a.order_date - 6 and a.order_date
    group by a.order_date
    order by a.order_date
""").fetchall()

# on 9 Dec the row window still counts 1 Dec; the date join does not
assert by_rows[-1][1] == 400
assert by_days[-1][1] == 200
```

If the grain has more keys than the date, say country, put them in the join
condition too. Otherwise one country's revenue leaks into another's total.

Gotcha: in Redshift an aggregate window function with `ORDER BY` needs an
explicit frame clause. Leave it out and the query is rejected, which is at
least louder than the wrong answer above.

Docs: [SUM window function, Amazon Redshift](https://docs.aws.amazon.com/redshift/latest/dg/r_WF_SUM.html)
