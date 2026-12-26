# 12 business questions — verified SQL results

## Q1

| delivered_orders |
| --- |
| 316981 |

```sql
SELECT COUNT(*) AS delivered_orders FROM delivered
```

## Q2

| city | net_gmv |
| --- | --- |
| Bengaluru | 32123771.74 |
| Mumbai | 29164027.49 |
| Gurugram | 17017372.66 |
| Hyderabad | 16815852.52 |

```sql
SELECT city, ROUND(SUM(net_gmv),2) AS net_gmv FROM launch GROUP BY city ORDER BY net_gmv DESC
```

## Q3

| night_share_pct |
| --- |
| 16.8904 |

```sql
SELECT ROUND(100.0*AVG(CASE WHEN band='Night' THEN 1.0 ELSE 0 END),4) AS night_share_pct FROM launch
```

## Q4

| band | aov |
| --- | --- |
| Day | 575.3 |
| Night | 475.08 |

```sql
SELECT band, ROUND(AVG(gmv),2) AS aov FROM launch GROUP BY band
```

## Q5

| band | on_time_pct |
| --- | --- |
| Day | 66.584 |
| Night | 80.3122 |

```sql
SELECT band, ROUND(100.0*AVG(ontime),4) AS on_time_pct FROM launch GROUP BY band
```

## Q6

| band | margin_per_order |
| --- | --- |
| Day | 97.17 |
| Night | -21.52 |

```sql
SELECT band, ROUND(SUM(revenue-rider_cost-packaging-store_cost)/COUNT(*),2) AS margin_per_order FROM launch GROUP BY band
```

## Q7

| city | margin_per_night_order |
| --- | --- |
| Hyderabad | -52.14 |

```sql
SELECT city, ROUND(SUM(margin)/COUNT(*),2) AS margin_per_night_order FROM launch WHERE band='Night' GROUP BY city ORDER BY SUM(margin)/COUNT(*) LIMIT 1
```

## Q8

| repeat_pct |
| --- |
| 85.7159 |

```sql
WITH n AS (SELECT customer_id, COUNT(*) AS orders FROM launch WHERE band='Night' GROUP BY customer_id) SELECT ROUND(100.0*AVG(CASE WHEN orders>=2 THEN 1.0 ELSE 0 END),4) AS repeat_pct FROM n
```

## Q9

| band | refund_rate_pct |
| --- | --- |
| Day | 1.8104 |
| Night | 2.7188 |

```sql
SELECT band, ROUND(100.0*SUM(refund)/SUM(gmv),4) AS refund_rate_pct FROM launch GROUP BY band
```

## Q10

| duplicate_rows_removed |
| --- |
| 3702 |

```sql
SELECT affected AS duplicate_rows_removed FROM audit WHERE issue='Duplicate order IDs'
```

## Q11

| raw_utc_rows |
| --- |
| 102224 |

```sql
SELECT affected AS raw_utc_rows FROM audit WHERE issue='UTC timestamps (raw)'
```

## Q12

| experiment_group | orders_per_assigned_user | lift_vs_control_pct |
| --- | --- | --- |
| control | 0.6501291742416994 | 0.0 |
| free_delivery | 0.74670584889563 | 14.855 |

```sql
WITH g AS (SELECT a.experiment_group, COUNT(l.order_id)*1.0/COUNT(DISTINCT a.customer_id) AS orders_per_assigned_user FROM assignment a LEFT JOIN launch l ON a.customer_id=l.customer_id AND l.band='Night' GROUP BY a.experiment_group) SELECT *, ROUND(100.0*(orders_per_assigned_user/(SELECT orders_per_assigned_user FROM g WHERE experiment_group='control')-1),4) AS lift_vs_control_pct FROM g
```

