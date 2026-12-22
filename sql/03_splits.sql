-- Split by query. Queries with the same normalised text always move together.
-- Stratified by label density. The order inside a stratum is a seeded hash, so it is reproducible.
SET search_path TO esci;

CREATE TABLE split_assignment AS
WITH density AS (
  SELECT q.query_id, q.query_norm, q.official_split, count(*) AS n_judged
  FROM queries q JOIN judgments j USING (query_id)
  GROUP BY q.query_id
), eligible AS (
  SELECT query_norm, avg(n_judged) AS density
  FROM density d
  WHERE official_split = 'train'
    AND NOT EXISTS (SELECT 1 FROM queries t
                    WHERE t.official_split = 'test' AND t.query_norm = d.query_norm)
  GROUP BY query_norm
), strata AS (
  SELECT query_norm, ntile(3) OVER (ORDER BY density, query_norm) AS stratum FROM eligible
), placed AS (
  SELECT query_norm,
         (row_number() OVER (PARTITION BY stratum ORDER BY md5('esci-split-13' || query_norm)) - 0.5)
           / count(*) OVER (PARTITION BY stratum) AS position
  FROM strata
)
SELECT d.query_id,
       d.n_judged,
       (CASE WHEN d.official_split = 'test' THEN 'test'
             WHEN p.position IS NULL        THEN 'dropped'
             WHEN p.position < 0.75         THEN 'train'
             WHEN p.position < 0.85         THEN 'dev'
             ELSE 'policy' END)::our_split AS split
FROM density d
LEFT JOIN placed p ON p.query_norm = d.query_norm AND d.official_split = 'train';
ALTER TABLE split_assignment ADD PRIMARY KEY (query_id);
ALTER TABLE split_assignment ADD FOREIGN KEY (query_id) REFERENCES queries;
CREATE INDEX split_assignment_split_idx ON split_assignment (split);
ANALYZE split_assignment;
