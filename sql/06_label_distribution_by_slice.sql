-- Label mix by query source and by query length, train split only.
SET search_path TO esci;

SELECT q.source,
       CASE WHEN n_tokens <= 2 THEN '1-2' WHEN n_tokens <= 4 THEN '3-4' ELSE '5+' END AS length,
       count(DISTINCT q.query_id) AS queries,
       round(avg((j.label = 'E')::int), 3) AS share_e,
       round(avg((j.label = 'S')::int), 3) AS share_s,
       round(avg((j.label = 'C')::int), 3) AS share_c,
       round(avg((j.label = 'I')::int), 3) AS share_i
FROM queries q
CROSS JOIN LATERAL (SELECT cardinality(string_to_array(q.query_norm, ' ')) AS n_tokens) t
JOIN split_assignment s USING (query_id)
JOIN judgments j USING (query_id)
WHERE s.split = 'train'
GROUP BY 1, 2 ORDER BY 1, 2;
