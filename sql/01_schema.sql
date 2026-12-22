-- ESCI in PostgreSQL. Offline only: the API never talks to this database.
DROP SCHEMA IF EXISTS esci CASCADE;
CREATE SCHEMA esci;
SET search_path TO esci;

CREATE TYPE locale AS ENUM ('us', 'es', 'jp');
CREATE TYPE esci_label AS ENUM ('E', 'S', 'C', 'I');
CREATE TYPE official_split AS ENUM ('train', 'test');
CREATE TYPE our_split AS ENUM ('train', 'dev', 'policy', 'test', 'dropped');

CREATE TABLE products (
  product_locale locale NOT NULL,
  product_id     text   NOT NULL,
  title          text,
  description    text,
  bullet_point   text,
  brand          text,
  color          text
);

-- Raw rows exactly as published, before they are normalised into queries and judgments.
CREATE TABLE examples (
  example_id     bigint         NOT NULL,
  query          text           NOT NULL,
  query_id       integer        NOT NULL,
  product_id     text           NOT NULL,
  product_locale locale         NOT NULL,
  label          esci_label     NOT NULL,
  small_version  boolean        NOT NULL,
  large_version  boolean        NOT NULL,
  split          official_split NOT NULL
);

CREATE TABLE sources (query_id integer NOT NULL, source text NOT NULL);
