import os
import json
import pandas as pd
from datetime import timedelta
from dotenv import load_dotenv
from openai import OpenAI

# 1. Load environment variables & secure the client
load_dotenv()
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
if not OPENAI_API_KEY:
    raise ValueError("CRITICAL ERROR: OPENAI_API_KEY is missing. Please set it in your .env file.")

client = OpenAI(api_key=OPENAI_API_KEY)


def map_columns_with_llm(df: pd.DataFrame, expected_schema: dict) -> pd.DataFrame:
    """
    Uses an LLM to map unknown CSV columns to our system's expected standard columns.
    """
    actual_columns = list(df.columns)
    sample_data = df.head(5).to_dict(orient="records")
    
    system_prompt = (
        "You are an intelligent data engineering assistant. "
        "Your job is to map foreign CSV column names to our system's standard column names. "
        "Return ONLY a valid JSON object where each key is a standard column name and each value "
        "is the matching uploaded column name. If a column is missing, set its value to null. "
        "Do NOT wrap the result in any outer key like 'mapping'. Just return the flat JSON object."
    )
    
    user_prompt = f"""
    Standard columns we need (with descriptions):
    {json.dumps(expected_schema, indent=2)}
    
    The uploaded CSV has these columns:
    {actual_columns}
    
    First 5 rows for context:
    {json.dumps(sample_data, indent=2, default=str)}
    
    Return a flat JSON object mapping each standard column name to its matching uploaded column name (or null if not found).
    Example: {{"Transaction_ID": "txn_id", "Transaction_Date": "date", "Payment_Method": null}}
    """
    
    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            response_format={"type": "json_object"},
            max_tokens=500,
            temperature=0.1
        )
        
        raw_content = response.choices[0].message.content.strip()
        if raw_content.startswith("```json"):
            raw_content = raw_content.removeprefix("```json").removesuffix("```").strip()
        elif raw_content.startswith("```"):
            raw_content = raw_content.removeprefix("```").removesuffix("```").strip()

        print(f"[LLM] Raw mapping response: {raw_content}", flush=True)
        
        parsed = json.loads(raw_content)

        # Handle both flat {"Standard": "actual"} and wrapped {"mapping": {"Standard": "actual"}}
        if "mapping" in parsed and isinstance(parsed["mapping"], dict):
            mapping_result = parsed["mapping"]
        else:
            mapping_result = parsed

        print(f"[LLM] Resolved mapping: {mapping_result}", flush=True)

        # Build rename dict: {actual_col -> standard_col}, skipping nulls
        rename_dict = {v: k for k, v in mapping_result.items() if v is not None}
        print(f"[LLM] Rename dict: {rename_dict}", flush=True)

        renamed_df = df.rename(columns=rename_dict)

        # Validate that all required standard columns now exist
        missing = [col for col in expected_schema.keys() if col not in renamed_df.columns]
        if missing:
            raise ValueError(
                f"Column mapping incomplete. Could not find matches for: {missing}. "
                f"Uploaded columns were: {actual_columns}"
            )

        return renamed_df

    except Exception as e:
        raise RuntimeError(f"Schema Intelligence (LLM column mapping) failed: {e}")



def run_tier_1_reconciliation(gateway_df: pd.DataFrame, bank_df: pd.DataFrame) -> dict:
    """
    Runs deterministic rule-based matching between gateway batches and bank statements.
    """
    gateway_df['Transaction_Date'] = pd.to_datetime(gateway_df['Transaction_Date'])
    bank_df['Post_Date'] = pd.to_datetime(bank_df['Post_Date'])

    matched_records = []
    unmatched_records = bank_df.copy()

    gateway_batches = gateway_df.groupby(['Transaction_Date', 'Payment_Method']).agg(
        total_gross=('Purchase_Amount', 'sum'),
        transaction_count=('Transaction_ID', 'count'),
        transaction_ids=('Transaction_ID', list)
    ).reset_index()

    gateway_batches['expected_net'] = (gateway_batches['total_gross'] * 0.985).round(2)

    for idx, batch in gateway_batches.iterrows():
        batch_date = batch['Transaction_Date']
        expected_amount = batch['expected_net']

        min_date = batch_date + timedelta(days=1)
        max_date = batch_date + timedelta(days=2)
        
        candidates = unmatched_records[
            (unmatched_records['Post_Date'] >= min_date) &
            (unmatched_records['Post_Date'] <= max_date) &
            (unmatched_records['Amount_Credit'] == expected_amount)
        ]
        
        if not candidates.empty:
            matched_bank_idx = candidates.index[0]
            matched_bank_row = unmatched_records.loc[matched_bank_idx]
            
            matched_records.append({
                'transaction_date': str(batch_date.date()),
                'settlement_date': str(matched_bank_row['Post_Date'].date()),
                'payment_method': batch['Payment_Method'],
                'gross_amount': float(batch['total_gross']),
                'expected_net': float(expected_amount),
                'bank_amount_settled': float(matched_bank_row['Amount_Credit']),
                'bank_narrative': str(matched_bank_row['Description']),
                'transaction_count': int(batch['transaction_count']),
                'status': 'MATCHED_DETERMINISTIC'
            })
            
            unmatched_records = unmatched_records.drop(index=matched_bank_idx)
        else:
            matched_records.append({
                'transaction_date': str(batch_date.date()),
                'settlement_date': None,
                'payment_method': batch['Payment_Method'],
                'gross_amount': float(batch['total_gross']),
                'expected_net': float(expected_amount),
                'bank_amount_settled': None,
                'bank_narrative': None,
                'transaction_count': int(batch['transaction_count']),
                'status': 'UNMATCHED_EXCEPTION'
            })

    return {
        "summary_records": matched_records,
        "unmatched_bank_df": unmatched_records
    }


def run_tier_2_ai_audit(unmatched_bank_df: pd.DataFrame) -> list:
    """
    Passes unconsumed bank records to the LLM agent for semantic discrepancy analysis.
    """
    VALID_CATEGORIES = {"SUSPICIOUS_ORPHAN", "FEE_DISCREPANCY", "UNCLAIMED_SETTLEMENT"}

    audit_results = []
    
    if unmatched_bank_df.empty:
        return audit_results

    for idx, bank_row in unmatched_bank_df.iterrows():
        system_prompt = (
            "You are an automated financial operations and reconciliation auditor. "
            "Analyze unconsumed bank credits that could not be deterministically matched "
            "to any settled payment gateway batch. "
            "You MUST return a valid JSON object with EXACTLY these fields:\n"
            "  - record_description (string): the bank transaction description\n"
            "  - amount (number): the credit amount\n"
            "  - category (string): MUST be one of: SUSPICIOUS_ORPHAN, FEE_DISCREPANCY, UNCLAIMED_SETTLEMENT\n"
            "  - action (string): recommended action (e.g. MANUAL_REVIEW_REQUIRED, ESCALATE_TO_FINANCE, HOLD_FOR_MATCHING)\n"
            "  - confidence_score (number): your confidence between 0.0 and 1.0\n"
            "  - explanation (string): a concise explanation of your classification\n\n"
            "Category definitions:\n"
            "  SUSPICIOUS_ORPHAN: credit has no plausible match — could be fraud or duplicate\n"
            "  FEE_DISCREPANCY: amount suggests a fee mismatch or processing error\n"
            "  UNCLAIMED_SETTLEMENT: likely a legitimate settlement delayed or miscoded\n"
        )
        
        user_prompt = f"""
        A bank deposit could not be deterministically matched to any settled gateway batch:
        - Post Date: {bank_row['Post_Date']}
        - Description: {bank_row['Description']}
        - Amount: ${bank_row['Amount_Credit']}
        
        Return ONLY a JSON object with the exact fields: record_description, amount, category, action, confidence_score, expert explanation.
        Example:
        {{
            "record_description": "STRIPE PAYOUT REF 9281",
            "amount": 4821.50,
            "category": "UNCLAIMED_SETTLEMENT",
            "action": "HOLD_FOR_MATCHING",
            "confidence_score": 0.85,
            "explanation": "Amount and timing are consistent with a delayed gateway settlement therefore this ...{'expert further explaination'}."
        }}
        """

        try:
            response = client.chat.completions.create(
                model="gpt-4o-mini", 
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                response_format={"type": "json_object"},
                max_tokens=800,
                temperature=0.1
            )

            raw_content = response.choices[0].message.content.strip()
            if raw_content.startswith("```json"):
                raw_content = raw_content.removeprefix("```json").removesuffix("```").strip()
            elif raw_content.startswith("```"):
                raw_content = raw_content.removeprefix("```").removesuffix("```").strip()

            result = json.loads(raw_content)

            # Normalize: ensure all required fields are present and valid
            category = str(result.get("category", "")).upper().strip()
            if category not in VALID_CATEGORIES:
                category = "SUSPICIOUS_ORPHAN"

            confidence = result.get("confidence_score", result.get("confidence", None))
            try:
                confidence = float(confidence)
                confidence = max(0.0, min(1.0, confidence))  # clamp to [0, 1]
            except (TypeError, ValueError):
                confidence = 0.5  # sensible default if LLM omits it

            audit_results.append({
                "record_description": str(result.get("record_description", bank_row['Description'])),
                "amount": float(result.get("amount", bank_row['Amount_Credit'])),
                "category": category,
                "action": str(result.get("action", "MANUAL_REVIEW_REQUIRED")),
                "confidence_score": confidence,
                "explanation": str(result.get("explanation", "No explanation provided.")),
            })
            
        except Exception as e:
            audit_results.append({
                "record_description": str(bank_row['Description']),
                "amount": float(bank_row['Amount_Credit']),
                "category": "SUSPICIOUS_ORPHAN",
                "action": "MANUAL_REVIEW_REQUIRED",
                "confidence_score": 0.5,
                "explanation": f"AI audit could not complete analysis: {str(e)}"
            })
            
    return audit_results