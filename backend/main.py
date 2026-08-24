from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import pandas as pd
import io

# Import our modular business logic from services.py
from services import (
    map_columns_with_llm, 
    run_tier_1_reconciliation, 
    run_tier_2_ai_audit
)
from models import ReconciliationResponse

app = FastAPI(
    title="Recon AI - Reconciliation Engine",
    description="Automated financial reconciliation and multi-tier AI anomaly detection API",
    version="1.0.0"
)

# Enable CORS for frontend communication
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Define what our system expects columns to look like for schema intelligence
GATEWAY_EXPECTED_SCHEMA = {
    "Transaction_ID": "Unique identifier for the transaction",
    "Transaction_Date": "The date the purchase was made (YYYY-MM-DD)",
    "Payment_Method": "The method of payment (e.g., card, transfer, paypal)",
    "Purchase_Amount": "The gross monetary value of the purchase"
}

BANK_EXPECTED_SCHEMA = {
    "Post_Date": "The date the deposit hit the bank account",
    "Description": "The bank narration or transaction description",
    "Amount_Credit": "The net settlement amount deposited"
}

@app.get("/")
def health_check():
    return {"status": "ok", "message": "Recon-AI is running."}

@app.post("/api/reconcile", response_model=ReconciliationResponse)
async def run_reconciliation(
    gateway_file: UploadFile = File(...), 
    bank_file: UploadFile = File(...)
):
    """
    Accepts Gateway and Bank CSV files, standardizes schemas using LLM intelligence,
    runs deterministic Tier 1 matching, and resolves exceptions via Tier 2 AI audit.
    """
    # --- Step 1: Validate file types (client error → 400) ---
    if not gateway_file.filename.endswith('.csv') or not bank_file.filename.endswith('.csv'):
        raise HTTPException(status_code=400, detail="Only CSV files are supported.")

    # --- Step 2: Parse CSVs (malformed file → 400) ---
    try:
        gateway_bytes = await gateway_file.read()
        bank_bytes = await bank_file.read()
        gateway_df = pd.read_csv(io.BytesIO(gateway_bytes))
        bank_df = pd.read_csv(io.BytesIO(bank_bytes))
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to parse CSV files: {str(e)}")

    # --- Step 3: Run reconciliation pipeline (server error → 500) ---
    try:
        # Schema Intelligence (LLM Normalization)
        standardized_gateway = map_columns_with_llm(gateway_df, GATEWAY_EXPECTED_SCHEMA)
        standardized_bank = map_columns_with_llm(bank_df, BANK_EXPECTED_SCHEMA)
        
        # Tier 1: Deterministic Matching Engine
        recon_results = run_tier_1_reconciliation(standardized_gateway, standardized_bank)
        
        # Tier 2: AI Anomaly Audit on unconsumed bank records
        ai_audit_results = run_tier_2_ai_audit(recon_results["unmatched_bank_df"])
        
        return {
            "status": "success",
            "metrics": {
                "total_gateway_rows": len(gateway_df),
                "total_bank_rows": len(bank_df),
                "deterministic_matches": len([r for r in recon_results["summary_records"] if r['status'] == 'MATCHED_DETERMINISTIC']),
                "unresolved_exceptions": len(ai_audit_results)
            },
            "reconciliation_ledger": recon_results["summary_records"],
            "ai_discrepancy_audit": ai_audit_results
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Reconciliation pipeline failed: {str(e)}")