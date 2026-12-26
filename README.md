# Zippto Night Owl | India AI Open, Round 2

## Decision
Do not expand blanket free delivery. Keep a tightly controlled pilot in Bengaluru (closest to break-even) and review Mumbai; redesign/limit Hyderabad and Gurugram hours unless cost per night improves. Night demand is real but current economics are negative.

## Reproduce
```bash
python -m pip install -r requirements.txt
python analysis.py
streamlit run app.py
```
Dataset is the supplied challenge ZIP, loaded directly without extracting large CSVs. The analysis produces `outputs/answers.md` (all 12 verified SQL queries + results), `queries.sql`, a data-quality audit, hourly/city economics, experiment statistics, weekly lift, and the full store-night ledger. `CFO_memo.pdf` is the one-page decision document. SQL runs against SQLite tables built by analysis.py; run that script first rather than trying to execute queries.sql against the original CSV.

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
- Bonus: day orders per assigned user by night-user status (descriptive, self-selection); trailing-four-week mean forecast with last-two-week holdout MAE.

## AI judgment / verification
ChatGPT (https://chatgpt.com/) assisted in drafting code, queries, dashboard and report. AI initially treated exact-row duplicates as the likely duplicate count (1,133); inspecting repeated order IDs revealed 2,569 additional semantic duplicates across alternate cities/timestamps. The correction verifies normalized business fields agree and removes 3,702 duplicates. AI also proposed allocation of empty store-night costs; the ledger confirms none are empty in this dataset yet supports that edge case. Automated checks reconcile row counts, city totals, night share, refund linkage, and all INR 2,060,800 fixed costs. Review the code and independently reproduce these results before asserting personal authorship or submitting.

## Deploy to Streamlit Community Cloud
1. Create a **public** GitHub repository named `zippto-night-owl`; upload the contents of this folder (not the outer folder or the ZIP itself). Include hidden .streamlit directory if supported; it is optional.
2. Go to https://share.streamlit.io/ and sign in. Select New app / deploy from GitHub, choose the repository, main branch and `app.py`.
3. Verify the dashboard loads, filters work, and it opens without login in an incognito window.
4. Submit the public repository URL, the deployed streamlit.app URL, and the public GitHub URL of CFO_memo.pdf. The repository also contains answers, audit and experiment evidence.
5. Do not submit before checking the public links and practicing the walkthrough.

## Suggested 3-line description
An analytical dashboard that evaluates late-night delivery profitability, customer demand and a randomized free-delivery experiment across four cities.
Built with Python, Pandas, SQL, SciPy and Streamlit, including reproducible cleaning, cost allocation, statistical uncertainty and interactive drill-down.
Next, test a smaller targeted pilot with revised fees and operating costs; monitor sustained order frequency, conversion and incremental margin.
