# Recon-AI

An intelligent, multi-tier financial reconciliation engine designed to automate the process of matching payment gateway data with bank settlement records. Recon-AI combines deterministic rule-based matching with AI-driven discrepancy resolution to reduce manual accounting overhead and surface financial anomalies instantly.

## Architecture

Recon-AI operates on a dual-tier reconciliation pipeline, designed to handle raw, unstandardized CSV data seamlessly.

### Pipeline Flow

1. **Schema Intelligence (Pre-processing)**
   The system accepts raw CSV uploads for both gateway transactions and bank statements. Instead of requiring strict, predefined column headers, the engine uses an LLM to dynamically map foreign or messy CSV headers to the system's internal standard schema. This allows operations teams to upload data directly from various payment providers (Stripe, PayPal, Square) without manual data transformation.

2. **Tier 1: Deterministic Matching**
   The engine aggregates gateway transaction data into daily settlement batches and applies configurable fee models (e.g., 1.5% net settlement). It then searches the bank ledger for expected net deposits within a standard rolling settlement window. Matches are recorded deterministically and removed from the active pool.

3. **Tier 2: AI Discrepancy Audit**
   Any bank credits that fail to match deterministically are isolated as exceptions. These unconsumed records are passed to an LLM agent equipped with strict structural constraints. The AI acts as a forensic auditor, analyzing the transaction narrative, amount, and date to categorize the anomaly, assign a confidence score, and recommend a resolution action.

## Tech Stack

The application is built using a modern, decoupled architecture designed for containerized deployment.

### Backend
* **FastAPI**: Provides a high-performance asynchronous API for handling concurrent file uploads and processing streams.
* **Pandas**: Powers the Tier 1 deterministic engine for fast, vectorized data aggregation and matching.
* **Pydantic**: Enforces strict schema validation for internal data structures and AI response formatting.
* **OpenAI (gpt-4o-mini)**: Drives the Schema Intelligence and Tier 2 Discrepancy Audit engines.

### Frontend
* **React (TypeScript)**: Delivers a strongly-typed, component-based user interface.
* **Vite**: Serves as the ultra-fast build tool and local development server.
* **Custom Vanilla CSS**: Implements a highly polished, glassmorphic UI design system without relying on heavy external utility frameworks.
* **Lucide React**: Provides clean, consistent iconography.

### Infrastructure
* **Docker & Docker Compose**: Orchestrates the multi-container environment.
* **Nginx**: Acts as the production reverse proxy, serving the compiled React SPA and routing API requests to the backend container.

## Use Cases & Target Audience

Recon-AI is built for financial operations teams dealing with high-volume, multi-channel payment streams.

### Potential Users
* **Financial Controllers**: To automate end-of-month reconciliation reporting and reduce time-to-close.
* **Accounts Receivable Teams**: To eliminate the manual spreadsheet-based matching of hundreds of daily transactions against bank deposits.
* **Fintech Startups**: To quickly integrate a scalable reconciliation ledger into their operations without building complex rule engines from scratch.

### Core Value Propositions
* **Zero-Config Data Ingestion**: The AI schema mapping removes the need for operations teams to manually clean or format CSV exports from different payment gateways before uploading.
* **Automated Exception Handling**: Instead of staring at a list of unmatched bank records, finance teams receive AI-categorized audits (e.g., "FEE DISCREPANCY" or "SUSPICIOUS ORPHAN") with clear explanations, drastically reducing investigative overhead.
* **Audit Trail Generation**: The system produces a clear, exportable ledger detailing exactly which transactions were bundled into which bank settlement, satisfying compliance and audit requirements.
