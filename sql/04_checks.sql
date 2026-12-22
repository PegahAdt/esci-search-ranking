-- Every row must report ok = true. The loader stops otherwise.
SET search_path TO esci;

WITH counts AS (
  SELECT q.official_split AS split, count(DISTINCT q.query_id) AS queries, count(*) AS judgments
  FROM queries q JOIN judgments j USING (query_id) GROUP BY 1
)
SELECT 'train queries = 20888' AS check_name, (SELECT queries FROM counts WHERE split = 'train') AS got,
       (SELECT queries FROM counts WHERE split = 'train') = 20888 AS ok
UNION ALL SELECT 'train judgments = 419653', (SELECT judgments FROM counts WHERE split = 'train'),
       (SELECT judgments FROM counts WHERE split = 'train') = 419653
UNION ALL SELECT 'test queries = 8956', (SELECT queries FROM counts WHERE split = 'test'),
       (SELECT queries FROM counts WHERE split = 'test') = 8956
UNION ALL SELECT 'test judgments = 181701', (SELECT judgments FROM counts WHERE split = 'test'),
       (SELECT judgments FROM counts WHERE split = 'test') = 181701
UNION ALL SELECT 'every query has one split', count(*), count(*) = 0
  FROM queries LEFT JOIN split_assignment s USING (query_id) WHERE s.split IS NULL
UNION ALL SELECT 'normalised text shared across splits', count(*), count(*) = 0
  FROM (SELECT q.query_norm FROM queries q JOIN split_assignment s USING (query_id)
        WHERE s.split <> 'dropped' GROUP BY q.query_norm HAVING count(DISTINCT s.split) > 1) x
UNION ALL SELECT 'official test queries outside test', count(*), count(*) = 0
  FROM queries q JOIN split_assignment s USING (query_id)
  WHERE (q.official_split = 'test') <> (s.split = 'test')
UNION ALL SELECT 'dropped queries not duplicated in test', count(*), count(*) = 0
  FROM queries q JOIN split_assignment s USING (query_id)
  WHERE s.split = 'dropped' AND NOT EXISTS (
    SELECT 1 FROM queries t WHERE t.official_split = 'test' AND t.query_norm = q.query_norm);
