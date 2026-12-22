-- One row per training query: positives by label, and the labelled negatives.
-- The Substitute arm is chosen later in the config, so S stays in its own column.
SET search_path TO esci;

SELECT q.query_id::text AS query_id,
       q.query,
       coalesce(array_agg(j.product_id ORDER BY j.product_id) FILTER (WHERE j.label = 'E'), '{}') AS exact,
       coalesce(array_agg(j.product_id ORDER BY j.product_id) FILTER (WHERE j.label = 'S'), '{}') AS substitute,
       coalesce(array_agg(j.product_id ORDER BY j.product_id) FILTER (WHERE j.label IN ('C', 'I')), '{}') AS negative
FROM queries q
JOIN split_assignment s USING (query_id)
JOIN judgments j USING (query_id)
WHERE s.split = 'train'
GROUP BY q.query_id
ORDER BY q.query_id;
