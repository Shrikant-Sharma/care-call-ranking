-- Earlier fills are always visible by the time a later fill is known.
-- Trim overlapping supply before intersecting with each lookback window.
CREATE TABLE marts.drug_days AS
WITH fills AS (
    SELECT member_id, drug, fill_day, fill_day + supply AS stop_day,
           MAX(fill_day + supply) OVER (
               PARTITION BY member_id, drug ORDER BY fill_day, fill_id
               ROWS BETWEEN UNBOUNDED PRECEDING AND 1 PRECEDING
           ) AS previous_stop
    FROM raw.fills
), covered AS (
    SELECT f.member_id, m.rank_day, f.drug, m.from_3, m.from_12,
           GREATEST(f.fill_day, COALESCE(f.previous_stop, f.fill_day)) AS start_day,
           LEAST(f.stop_day, m.rank_day) AS stop_day, f.fill_day + 45 AS known_day
    FROM fills f JOIN clean.months m ON f.member_id = m.member_id
    WHERE m.eligible AND f.fill_day + 45 <= m.rank_day AND f.stop_day > m.from_12
)
SELECT member_id, rank_day, drug,
       SUM(GREATEST(0, stop_day - GREATEST(start_day, from_3))) AS days_3,
       SUM(stop_day - GREATEST(start_day, from_12)) AS days_12,
       MAX(known_day) AS latest_fill
FROM covered WHERE start_day < stop_day
GROUP BY member_id, rank_day, drug;
