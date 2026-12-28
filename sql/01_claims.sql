-- Payment is a repeated header. Some equipment lines have different service dates.
CREATE TABLE clean.claims AS
SELECT member_id, kind, claim_id, MIN(first_day) AS first_day,
       MAX(last_day) AS last_day, MAX(last_day) + 45 AS known_day,
       MAX(paid) AS paid, MAX(emergency) AS emergency,
       MAX(CASE WHEN dx LIKE '%|I10%' THEN 1 ELSE 0 END) AS i10,
       MAX(CASE WHEN dx LIKE '%|E11%' THEN 1 ELSE 0 END) AS e11,
       MAX(CASE WHEN dx LIKE '%|I50%' THEN 1 ELSE 0 END) AS i50,
       MAX(CASE WHEN dx LIKE '%|N18%' THEN 1 ELSE 0 END) AS n18,
       MAX(CASE WHEN dx LIKE '%|J44%' THEN 1 ELSE 0 END) AS j44
FROM raw.lines
GROUP BY member_id, kind, claim_id;

-- Contiguous coverage stops at the first gap, even if the member returns.
CREATE TABLE clean.months AS
WITH breaks AS (
    SELECT e.*, CASE WHEN LAG(next_month) OVER (
        PARTITION BY member_id ORDER BY rank_day
    ) = rank_day THEN 0 ELSE 1 END AS new_period
    FROM raw.enrollment e
), periods AS (
    SELECT b.*, SUM(new_period) OVER (
        PARTITION BY member_id ORDER BY rank_day ROWS UNBOUNDED PRECEDING
    ) AS period_id
    FROM breaks b
), spans AS (
    SELECT member_id, rank_date, rank_day, from_3, from_12, next_month,
           MAX(next_month) OVER (PARTITION BY member_id, period_id) AS cover_end
    FROM periods
)
-- Inpatient observations stop on March 2 even for members with later coverage.
SELECT s.*, cover_end >= rank_day + 90 AND rank_date + 89 <= DATE '2023-03-02' AS eligible
FROM spans s;
