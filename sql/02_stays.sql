-- A null ranking day denotes the complete timeline used only for outcomes.
-- Merge the *known* claims again on each ranking day. A future bridging
-- claim must never join two earlier stays in the history used for scoring.
CREATE TABLE clean.episodes AS
WITH hospital AS (
    SELECT member_id, claim_id, first_day, last_day, known_day
    FROM clean.claims WHERE kind = 'inpatient'
), visible AS (
    SELECT h.*, m.rank_day
    FROM hospital h JOIN clean.months m ON h.member_id = m.member_id
    WHERE m.eligible AND h.known_day <= m.rank_day
    UNION ALL
    SELECT h.*, NULL AS rank_day FROM hospital h
), prior AS (
    SELECT v.*, MAX(last_day) OVER (
        PARTITION BY member_id, rank_day ORDER BY first_day, last_day, claim_id
        ROWS BETWEEN UNBOUNDED PRECEDING AND 1 PRECEDING
    ) AS prior_end
    FROM visible v
), grouped AS (
    SELECT p.*, SUM(CASE WHEN first_day <= prior_end + 1 THEN 0 ELSE 1 END) OVER (
        PARTITION BY member_id, rank_day ORDER BY first_day, last_day, claim_id
        ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
    ) AS episode
    FROM prior p
)
SELECT member_id, rank_day, MIN(first_day) AS first_day, MAX(last_day) AS last_day
FROM grouped
GROUP BY member_id, rank_day, episode;

CREATE TABLE clean.stays AS
SELECT member_id, first_day, last_day FROM clean.episodes WHERE rank_day IS NULL;
