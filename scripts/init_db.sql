-- Creates the amphoras data database alongside the Airflow metadata database.
-- Runs automatically on first postgres container start via docker-entrypoint-initdb.d.
CREATE DATABASE amphoras;
