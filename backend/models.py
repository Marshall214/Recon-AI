from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any

class BankDiscrepancyResolution(BaseModel):
    record_description: str
    amount: float
    category: str = Field(description="One of: 'SUSPICIOUS_ORPHAN', 'FEE_DISCREPANCY', 'UNCLAIMED_SETTLEMENT'")
    action: str = Field(description="Recommended next step for the finance team")
    confidence_score: float = Field(description="Confidence score between 0.0 and 1.0")
    explanation: str

class ReconciliationResponse(BaseModel):
    status: str
    metrics: Dict[str, Any]
    reconciliation_ledger: List[Dict[str, Any]]
    ai_discrepancy_audit: List[Dict[str, Any]]