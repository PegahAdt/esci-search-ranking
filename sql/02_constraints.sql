-- Added after the bulk load, which is faster and still fails loudly on bad data.
SET search_path TO esci;

ALTER TABLE products ADD PRIMARY KEY (product_locale, product_id);
ALTER TABLE examples ADD PRIMARY KEY (example_id);
ALTER TABLE examples ADD FOREIGN KEY (product_locale, product_id)
  REFERENCES products (product_locale, product_id);
ALTER TABLE sources ADD PRIMARY KEY (query_id);

-- The benchmark: US English, small version (ESCI Task 1).
CREATE TABLE queries AS
SELECT DISTINCT e.query_id,
       e.query,
       lower(btrim(regexp_replace(e.query, '\s+', ' ', 'g'))) AS query_norm,
       e.split AS official_split,
       coalesce(s.source, 'unknown') AS source
FROM examples e
LEFT JOIN sources s USING (query_id)
WHERE e.product_locale = 'us' AND e.small_version;
ALTER TABLE queries ADD PRIMARY KEY (query_id);
CREATE INDEX queries_norm_idx ON queries (query_norm);

CREATE TABLE judgments AS
SELECT e.query_id, e.product_id, 'us'::locale AS product_locale, e.label
FROM examples e
WHERE e.product_locale = 'us' AND e.small_version;
ALTER TABLE judgments ADD PRIMARY KEY (query_id, product_id);
ALTER TABLE judgments ADD FOREIGN KEY (query_id) REFERENCES queries;
ALTER TABLE judgments ADD FOREIGN KEY (product_locale, product_id)
  REFERENCES products (product_locale, product_id);
CREATE INDEX judgments_product_idx ON judgments (product_id);
CREATE INDEX judgments_label_idx ON judgments (label);
ANALYZE;
