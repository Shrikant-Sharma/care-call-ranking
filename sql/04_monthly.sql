CREATE TABLE marts.monthly AS
WITH months AS (
    SELECT * FROM clean.months WHERE eligible
), medical AS (
    SELECT m.member_id, m.rank_day,
           SUM(CASE WHEN c.last_day >= m.from_3 THEN c.paid ELSE 0 END) AS spend_3,
           SUM(c.paid) AS spend_12,
           COUNT(DISTINCT CASE WHEN c.kind IN ('carrier','outpatient','inpatient')
               AND c.first_day >= m.from_3 THEN c.first_day END) AS visits_3,
           COUNT(DISTINCT CASE WHEN c.kind IN ('carrier','outpatient','inpatient')
               AND c.first_day >= m.from_12 THEN c.first_day END) AS visits_12,
           COUNT(DISTINCT CASE WHEN c.emergency = 1 AND c.first_day >= m.from_3
               THEN c.first_day END) AS ed_3,
           COUNT(DISTINCT CASE WHEN c.emergency = 1 AND c.first_day >= m.from_12
               THEN c.first_day END) AS ed_12,
           MAX(CASE WHEN c.last_day >= m.from_3 THEN c.i10 ELSE 0 END)
             + MAX(CASE WHEN c.last_day >= m.from_3 THEN c.e11 ELSE 0 END)
             + MAX(CASE WHEN c.last_day >= m.from_3 THEN c.i50 ELSE 0 END)
             + MAX(CASE WHEN c.last_day >= m.from_3 THEN c.n18 ELSE 0 END)
             + MAX(CASE WHEN c.last_day >= m.from_3 THEN c.j44 ELSE 0 END) AS conditions_3,
           MAX(c.i10) + MAX(c.e11) + MAX(c.i50) + MAX(c.n18) + MAX(c.j44) AS conditions_12,
           MAX(c.known_day) AS last_medical
    FROM months m JOIN clean.claims c ON m.member_id = c.member_id
    WHERE c.known_day <= m.rank_day AND c.last_day >= m.from_12
    GROUP BY m.member_id, m.rank_day
), pharmacy AS (
    SELECT m.member_id, m.rank_day,
           SUM(CASE WHEN f.fill_day >= m.from_3 THEN f.paid ELSE 0 END) AS spend_3,
           SUM(f.paid) AS spend_12, MAX(f.fill_day + 45) AS last_rx
    FROM months m JOIN raw.fills f ON m.member_id = f.member_id
    WHERE f.fill_day + 45 <= m.rank_day AND f.fill_day >= m.from_12
    GROUP BY m.member_id, m.rank_day
), drugs AS (
    SELECT member_id, rank_day, COUNT(CASE WHEN days_3 > 0 THEN 1 END) AS drugs_3,
           COUNT(*) AS drugs_12, SUM(days_3) AS drug_days_3, SUM(days_12) AS drug_days_12,
           MAX(latest_fill) AS last_supply
    FROM marts.drug_days GROUP BY member_id, rank_day
), history AS (
    SELECT m.member_id, m.rank_day,
           COUNT(CASE WHEN e.first_day >= m.from_3 THEN 1 END) AS stays_3,
           COUNT(CASE WHEN e.first_day >= m.from_12 THEN 1 END) AS stays_12,
           m.rank_day - MAX(CASE WHEN e.last_day >= m.from_3 THEN e.last_day END) AS recency_3,
           m.rank_day - MAX(e.last_day) AS recency_12
    FROM months m JOIN clean.episodes e USING (member_id, rank_day)
    WHERE e.last_day >= m.from_12
    GROUP BY m.member_id, m.rank_day
), outcomes AS (
    SELECT m.member_id, m.rank_day, COUNT(*) AS stay_starts
    FROM months m JOIN clean.stays s ON m.member_id = s.member_id
    WHERE s.first_day >= m.rank_day AND s.first_day < m.rank_day + 90
    GROUP BY m.member_id, m.rank_day
)
SELECT m.member_id, m.rank_date, m.rank_day,
       COALESCE(c.spend_3, 0) + COALESCE(p.spend_3, 0) AS spend_3,
       COALESCE(c.spend_12, 0) + COALESCE(p.spend_12, 0) AS spend_12,
       COALESCE(c.visits_3, 0) AS visits_3, COALESCE(c.visits_12, 0) AS visits_12,
       COALESCE(c.ed_3, 0) AS ed_3, COALESCE(c.ed_12, 0) AS ed_12,
       COALESCE(h.stays_3, 0) AS stays_3, COALESCE(h.stays_12, 0) AS stays_12,
       h.recency_3, h.recency_12,
       COALESCE(d.drugs_3, 0) AS drugs_3, COALESCE(d.drugs_12, 0) AS drugs_12,
       COALESCE(d.drug_days_3, 0) AS drug_days_3, COALESCE(d.drug_days_12, 0) AS drug_days_12,
       COALESCE(c.conditions_3, 0) AS conditions_3, COALESCE(c.conditions_12, 0) AS conditions_12,
       NULLIF(GREATEST(COALESCE(c.last_medical, -1), COALESCE(p.last_rx, -1),
                       COALESCE(d.last_supply, -1)), -1) AS latest_known_day,
       CASE WHEN o.stay_starts > 0 THEN 1 ELSE 0 END AS target,
       COALESCE(o.stay_starts, 0) AS stay_starts
FROM months m
LEFT JOIN medical c USING (member_id, rank_day)
LEFT JOIN pharmacy p USING (member_id, rank_day)
LEFT JOIN drugs d USING (member_id, rank_day)
LEFT JOIN history h USING (member_id, rank_day)
LEFT JOIN outcomes o USING (member_id, rank_day);
