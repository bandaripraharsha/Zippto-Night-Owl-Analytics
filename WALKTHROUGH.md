# Walkthrough practice (20 minutes)

1. What is your project? The objective is to decide if Zippto's night service makes a profit and whether waiving delivery fees creates a sustainable habit. I used 16 weeks of data and isolated 8 weeks after launch.
2. Why wasn't dropping exact duplicates enough? Same order ID was recorded in two source systems with different city spelling and timestamps. Exact duplicate count 1,133; after normalization, 2,569 more. I verified business fields match and kept one row per order ID.
3. How did you handle UTC? Legacy POS timestamps ending Z are UTC. Convert to Asia/Kolkata (+5:30), app timestamps are already local. This matters because a UTC evening can actually be a night order in IST.
4. What about refunds? The original delivered order stays in the dataset. Separate negative refund rows end in -R; strip the suffix to link them, aggregate the positive refund, and deduct from net GMV. Do not count refunds as additional orders.
5. What is margin? Gross goods contribution 22% × (GMV − discount) + delivery fee, minus rider cost by local hour, packaging INR 7, and apportioned INR 2,300 per enabled store-night. Allocate all 896 store-nights, including empty ones if present. Night -21.52 vs day +97.17 INR.
6. Why not average rider costs? Night cost depends on hourly rate, so join by the local order hour before aggregating.
7. Why all assigned customers? Randomized groups include customers who did not order; excluding them biases frequency and conversion. Frequency 0.746706 vs 0.650129, lift 14.855%.
8. Is free delivery effective? It raises frequency but not conversion or AOV convincingly, and reduces variable margin by INR 12.48/assigned user. Weekly lift fades to near zero. Frequency effect 95% CI .067–.126 additional orders/user; randomization balance checks show no detected imbalance, not proof.
9. Could results be wrong? Only eight post-launch weeks, novelty may coincide with other time effects, delivery margins depend on cost assumptions, refunds may reduce margins further, and shared fixed cost allocation is not the causal incremental effect. Customer-level uncertainty avoids pretending each order is independent.
10. Your recommendation? Stop blanket fee waivers, redesign worst-performing cities first and pilot tighter hours in Bengaluru. Establish break-even/retention targets and rerun randomization.
11. AI was wrong where? Exact duplicates alone undercounted the problem; we compared order IDs and normalized the source timestamps and city names. I must reproduce and validate results before interview.
12. What is the dashboard filter logic? Filter the delivered post-launch data; the six KPIs and charts update. The official 12 answers and randomized experiment remain fixed to protect their definitions.
