import os
import json
import glob
from google import genai
from pydantic import BaseModel, Field
from typing import List, Optional

# Define the expected JSON structure using Pydantic
class ExtractedFields(BaseModel):
    policy_number: Optional[str] = Field(description="Policy Number")
    policyholder_name: Optional[str] = Field(description="Policyholder Name")
    effective_dates: Optional[str] = Field(description="Effective Dates")
    incident_date: Optional[str] = Field(description="Incident Date")
    incident_time: Optional[str] = Field(description="Incident Time")
    location: Optional[str] = Field(description="Location")
    description: Optional[str] = Field(description="Description")
    claimant: Optional[str] = Field(description="Claimant")
    third_parties: Optional[str] = Field(description="Third Parties")
    contact_details: Optional[str] = Field(description="Contact Details")
    asset_type: Optional[str] = Field(description="Asset Type")
    asset_id: Optional[str] = Field(description="Asset ID")
    estimated_damage: Optional[float] = Field(description="Estimated Damage as a number (e.g. 25000 for $25,000)")
    claim_type: Optional[str] = Field(description="Claim Type")
    attachments: Optional[str] = Field(description="Attachments")
    initial_estimate: Optional[str] = Field(description="Initial Estimate")

class ClaimAssessment(BaseModel):
    extractedFields: ExtractedFields
    missingFields: List[str] = Field(description="List of mandatory fields that are missing or empty")
    recommendedRoute: str = Field(description="One of: 'Fast-track', 'Manual review', 'Investigation Flag', 'Specialist Queue'")
    reasoning: str = Field(description="Explanation for the routing decision")

def process_claims():
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        print("Please set the GEMINI_API_KEY environment variable.")
        return

    client = genai.Client()

    prompt = """
    You are an autonomous insurance claims processing agent. 
    Extract the key fields from the provided First Notice of Loss (FNOL) document.
    Do not infer, assume, or hallucinate missing fields. Only extract values explicitly present in the document text.
    
    Identify any missing mandatory fields (from the fields requested).
    
    Apply the following routing rules strictly in this priority order:
    1. If any mandatory field is missing (e.g., Policy Number, Policyholder Name, Incident Date, etc.) -> 'Manual review'
    2. If the claim type is 'injury' (or similar like bodily injury) -> 'Specialist Queue'
    3. If the description contains words like "fraud", "inconsistent", or "staged" -> 'Investigation Flag'
    4. If the estimated damage is less than 25,000 -> 'Fast-track'
    5. Otherwise -> 'Manual review'
    
    Provide the extracted fields, the list of missing fields, the recommended route, and a short explanation (reasoning) for the routing decision.
    """

    claim_files = glob.glob("data/*.txt")
    if not claim_files:
        print("No claim files found in the 'data' directory.")
        return

    for file_path in claim_files:
        print(f"\nProcessing {file_path}...")
        with open(file_path, "r") as f:
            fnol_text = f.read()

        try:
            response = client.models.generate_content(
                model='gemini-2.5-flash',
                contents=[prompt, fnol_text],
                config={
                    'response_mime_type': 'application/json',
                    'response_schema': ClaimAssessment,
                    'temperature': 0.1
                },
            )
            print(f"--- Results for {os.path.basename(file_path)} ---")
            print(json.dumps(json.loads(response.text), indent=2))
        except Exception as e:
            print(f"Error processing {file_path}: {e}")

if __name__ == "__main__":
    process_claims()
