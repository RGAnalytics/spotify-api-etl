# High-Volume Spotify Metadata ETL Pipeline

## Architecture Overview
This repository contains a modular, production-grade ETL (Extract, Transform, Load) pipeline designed to process high-volume stream tracking logs, resolve track metadata via the Spotify Web API, and persist structured schematics into a target relational database (MySQL).

The codebase explicitly avoids monolithic script execution by separating system responsibilities into clear engineering layers:
* **Ingestion (`src/data_ingestion.py`):** Implements memory-efficient stream generators to chunk massive log inputs safely without causing RAM spikes.
* **Transformation (`src/data_transformer.py`):** Standardizes incoming API payloads, runs data-validation filters, and engineers raw duration metrics from milliseconds into decimal minutes.
* **Storage Loader (`src/database_loader.py`):** Manages relational database transactions and uses idempotent constraints (`ON DUPLICATE KEY UPDATE`) to guarantee execution safety and eliminate data duplication risks.
* **Orchestration (`main.py`):** Serves as the central pipeline controller managing environment configurations, API credentials, and execution flow.

## Local Configuration & Deployment
1. Ensure a target MySQL instance is active and initialize the storage engine structure using:
   ```bash
   mysql -u root -p < database/schema.sql