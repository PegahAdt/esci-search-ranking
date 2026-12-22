-- Numbers for the data card, as (topic, name, value). The test split appears only as sizes.
SET search_path TO esci;

SELECT 'queries' AS topic, split::text AS name, count(*)::float AS value FROM split_assignment GROUP BY split
UNION ALL
SELECT 'judgments', s.split::text, count(*) FROM judgments j JOIN split_assignment s USING (query_id) GROUP BY s.split
UNION ALL
SELECT 'labels', s.split || ' ' || j.label, count(*)
FROM judgments j JOIN split_assignment s USING (query_id)
WHERE s.split IN ('train', 'dev', 'policy') GROUP BY s.split, j.label
UNION ALL
SELECT 'judged_per_query', 'dev p' || p, percentile_cont(p / 100.0) WITHIN GROUP (ORDER BY n_judged)
FROM split_assignment, unnest(ARRAY[5, 50, 95, 100]) AS p WHERE split = 'dev' GROUP BY p
UNION ALL
SELECT 'queries_without_exact', s.split::text, count(*) FROM split_assignment s
WHERE s.split IN ('train', 'dev', 'policy') AND NOT EXISTS (
  SELECT 1 FROM judgments j WHERE j.query_id = s.query_id AND j.label = 'E') GROUP BY s.split
UNION ALL
SELECT 'catalogue', 'us products', count(*) FROM products WHERE product_locale = 'us'
UNION ALL
SELECT 'missing_rate', f.name, avg((coalesce(btrim(f.value), '') = '')::int)
FROM products p CROSS JOIN LATERAL (VALUES
  ('title', p.title), ('brand', p.brand), ('bullet_point', p.bullet_point),
  ('description', p.description), ('color', p.color)) AS f(name, value)
WHERE p.product_locale = 'us' GROUP BY f.name
UNION ALL
SELECT 'products_judged_in_two_splits', a.split || '-' || b.split, count(DISTINCT x.product_id)
FROM judgments x JOIN split_assignment a ON a.query_id = x.query_id
JOIN judgments y USING (product_id) JOIN split_assignment b ON b.query_id = y.query_id
WHERE a.split = 'train' AND b.split IN ('dev', 'policy') GROUP BY a.split, b.split;
