# Autonomous Insurance Claims Processing Agent

This is a lightweight AI-powered agent designed to process First Notice of Loss (FNOL) documents.

## Features
- Extracts key fields (Policy info, Incident info, Involved parties, Asset details) from FNOL documents.
- Identifies missing or inconsistent fields.
- Classifies and routes the claim automatically based on predefined rules.
- Provides a short JSON-formatted explanation for its routing decision.

## Routing Rules Implemented
1. If any mandatory field is missing → **Manual review**
2. If claim type = injury → **Specialist Queue**
3. If description contains words like “fraud”, “inconsistent”, “staged” → **Investigation Flag**
4. If estimated damage < $25,000 → **Fast-track**
5. Otherwise → **Manual review**

## Prerequisites
- Python 3.9+
- A Google Gemini API key.

## Installation

1. Clone this repository (or navigate to the project directory).
2. Install the required dependencies:
```bash
pip install google-genai pydantic
```
3. Set your Gemini API key as an environment variable:
```bash
# Windows
set GEMINI_API_KEY=your_api_key_here

# macOS/Linux
export GEMINI_API_KEY=your_api_key_here
```

## Running the Agent
The project includes dummy FNOL documents in the `data/` folder.

To process these documents, simply run:
```bash
python agent.py
```

## Output Format
The agent prints the structured JSON output directly to the console for each document:
```json
{
  "extractedFields": { ... },
  "missingFields": [ ... ],
  "recommendedRoute": "Fast-track",
  "reasoning": "Estimated damage is less than $25,000 and no mandatory fields are missing."
}
```
