# Zippto Night Owl | India AI Open, Round 2

## Decision
Do not expand blanket free delivery. Keep a tightly controlled pilot in Bengaluru (closest to break-even) and review Mumbai; redesign/limit Hyderabad and Gurugram hours unless cost per night improves. Night demand is real but current economics are negative.

## Reproduce
```bash
python -m pip install -r requirements.txt
python analysis.py
python -m streamlit run app.py
```
The analysis reads `dataset.zip` directly, validates and cleans the data, and generates all 12 SQL answers, profitability metrics, experiment results and data quality checks.
SQL queries run against cleaned SQLite tables. The five-page `Zippto_Night_Owl_Report.pdf` includes the complete business analysis, forecasting results and one-page CFO memo.

## Definitions and methodology
- All 16 weeks: 3 Aug–22 Nov 2026. Post-launch: 28 Sep–22 Nov inclusive, midnight in IST; night is [00:00,04:00). Refund rows after the window are linked to their original order, rather than used to determine order date.
- Normalize city spellings and UTC/IST representations before deduplicating identical order IDs; assert all business fields agree. Exclude test and cancelled rows. Link refund rows by stripping -R. Counts reconcile: 340,249 - 3,702 - 900 - 8,661 - 10,005 = 316,981. Raw counts: UTC 102,224; city aliases 102,359. Promo code null means no recorded promo; delivered minutes are missing only for non-delivered rows.
- Net GMV = GMV minus linked refund. AOV = original GMV / delivered order count. On-time includes equality with promised minutes.
- Cost sheet: revenue = 22% × (GMV − discount) + delivery fee. Margin = revenue − hourly rider cost − 7 INR packaging − night store operating cost. Charge every enabled store-night (16 stores × 56 nights × INR 2,300 = INR 2,060,800), spread over active store-night orders; if no orders, assign the cost to same city/date night orders, falling back to city/week. Actual dataset has zero empty store-nights. Refunds are counted in net GMV and separately shown as a sensitivity reducing goods margin by 22% of refund, because the cost sheet's official revenue formula does not subtract refunds.
- Experiment: intention-to-treat, 42,000 assigned users, even users with no night orders. Check 50/50 sample ratio (exact binomial), city balance (chi-square) and pre-launch orders (Welch test). Conversion is any night delivery; frequency is night deliveries per assigned user. Welch tests and normal 95% intervals use customer-level means. For AOV and margin/order, ratio-of-sums with customer-clustered delta-method standard errors. Unadjusted exploratory p-values; order-level tests would understate dependence. Allocated fixed cost is shared; variable margin per assigned user is a more defensible incremental metric. Weekly lift is descriptive, not proof of novelty mechanism.
- Dashboard filters city, night/day, launch week and experiment group; official answers and randomized readout stay unfiltered. Repeat rate within selected filters is share of purchasing customers with 2+ deliveries. Drill-down to store/hour.

## Results
- Night share 16.8904%; 29,343 night orders vs 144,383 day orders.
- Night AOV INR 475.08 vs day INR 575.30; on-time 80.3122% vs 66.5840%.
- Night CM/order -INR 21.52 vs +INR 97.17 day; total night CM -INR 631,513.43 approximately. Hyderabad worst at -INR 52.14/order.
- Night repeat rate 85.7159%; refund rate 2.7188% night vs 1.8104% day.
- Free-delivery frequency 0.746706 vs 0.650129, lift 14.855%; difference 0.09658 (95% CI 0.06696–0.12619; p=1.66e-10).
- Conversion: 21.53% vs 21.18%; difference 0.35 percentage points (95% CI -0.43 to 1.14 pp; p=.377). No clear conversion effect. AOV difference INR 0.99 (95% CI -4.21 to 6.19; p=.708).
- Free delivery reduces variable margin/assigned user by INR 12.48 (95% CI -14.16 to -10.80). Fully allocated margin/assigned user lower by INR 19.17 (95% CI -20.50 to -17.84).
- Weekly frequency lift 36.57% in week 1, -0.03% in week 8. Randomization balance checks: sample ratio p=.341, city p=.492, pre-order frequency p=.826. No detected imbalance is not proof of perfect randomization.
- Demand forecasting: compared a trailing 28-day mean, weekday seasonal mean and trend with weekday regression. The weekday seasonal mean was selected through validation, achieving a holdout MAE of 23.4 orders/day and forecasting approximately 3,668 night orders per week.
 
 ## Dashboard features
- Overview: business KPIs and weekly performance.
- Locations: city, store and hourly analysis.
- Profitability: contribution analysis and interactive break-even simulator.
- Delivery Fees: fee comparison and randomized A/B experiment.
- Forecast: three forecasting models with validation and a 28-day outlook.
- Business Questions: all 12 answers with SQL queries.
- Data Integrity: cleaning audit and reconciliation.

## Project links
- [Live dashboard](https://zippto-night-owl-decision-lab.streamlit.app/)
- [Business analysis report](./Zippto_Night_Owl_Report.pdf)
- [SQL queries](./queries.sql) 

## AI judgment / verification
ChatGPT (https://chatgpt.com/) assisted in drafting code, queries, dashboard and report. AI initially treated exact-row duplicates as the likely duplicate count (1,133); inspecting repeated order IDs revealed 2,569 additional semantic duplicates across alternate cities/timestamps. The correction verifies normalized business fields agree and removes 3,702 duplicates. AI also proposed allocation of empty store-night costs; the ledger confirms none are empty in this dataset yet supports that edge case. Automated checks reconcile row counts, city totals, night share, refund linkage, and all INR 2,060,800 fixed costs. I reproduced the analysis locally and verified the order counts, query results, and dashboard filters.

## Project summary
Zippto Night Owl evaluates late-night delivery profitability, customer behaviour and the impact of free delivery across four cities. It combines reproducible SQL analysis, randomized experiment evaluation, interactive break-even simulation and validated demand forecasting to support operational decisions.
