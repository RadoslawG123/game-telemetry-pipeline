-- Schema for the result tables of the ETL, kept apart from raw_events in public (D42).
-- It is created on the first run and kept afterwards; the tables in it are
-- dropped and created again by the other files on every run.
CREATE SCHEMA IF NOT EXISTS analytics;