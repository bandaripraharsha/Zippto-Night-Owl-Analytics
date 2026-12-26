-- Q1
SELECT COUNT(*) AS delivered_orders FROM delivered;

-- Q2
SELECT city, ROUND(SUM(net_gmv),2) AS net_gmv FROM launch GROUP BY city ORDER BY net_gmv DESC;

-- Q3
SELECT ROUND(100.0*AVG(CASE WHEN band='Night' THEN 1.0 ELSE 0 END),4) AS night_share_pct FROM launch;

-- Q4
SELECT band, ROUND(AVG(gmv),2) AS aov FROM launch GROUP BY band;

-- Q5
SELECT band, ROUND(100.0*AVG(ontime),4) AS on_time_pct FROM launch GROUP BY band;

-- Q6
SELECT band, ROUND(SUM(revenue-rider_cost-packaging-store_cost)/COUNT(*),2) AS margin_per_order FROM launch GROUP BY band;

-- Q7
SELECT city, ROUND(SUM(margin)/COUNT(*),2) AS margin_per_night_order FROM launch WHERE band='Night' GROUP BY city ORDER BY SUM(margin)/COUNT(*) LIMIT 1;

-- Q8
WITH n AS (SELECT customer_id, COUNT(*) AS orders FROM launch WHERE band='Night' GROUP BY customer_id) SELECT ROUND(100.0*AVG(CASE WHEN orders>=2 THEN 1.0 ELSE 0 END),4) AS repeat_pct FROM n;

-- Q9
SELECT band, ROUND(100.0*SUM(refund)/SUM(gmv),4) AS refund_rate_pct FROM launch GROUP BY band;

-- Q10
SELECT affected AS duplicate_rows_removed FROM audit WHERE issue='Duplicate order IDs';

-- Q11
SELECT affected AS raw_utc_rows FROM audit WHERE issue='UTC timestamps (raw)';

-- Q12
WITH g AS (SELECT a.experiment_group, COUNT(l.order_id)*1.0/COUNT(DISTINCT a.customer_id) AS orders_per_assigned_user FROM assignment a LEFT JOIN launch l ON a.customer_id=l.customer_id AND l.band='Night' GROUP BY a.experiment_group) SELECT *, ROUND(100.0*(orders_per_assigned_user/(SELECT orders_per_assigned_user FROM g WHERE experiment_group='control')-1),4) AS lift_vs_control_pct FROM g;