# RFQ Confidence Copilot

RFQ Confidence Copilot is a Streamlit app that helps industrial sales teams review inbound request-for-quote emails before creating a quote. The app extracts key RFQ details with Groq, compares the request against a product catalog, ranks likely SKU matches, and recommends whether the request is ready to quote or needs human review.

## What the App Does

- Parses RFQ emails into structured fields such as product type, material, size, pressure rating, quantity, urgency, and industry.
- Matches the extracted request against `catalog.csv` using a weighted fuzzy scoring approach.
- Shows the top SKU matches with confidence scores and match reasons.
- Flags missing or ambiguous fields before the quote moves downstream.
- Generates a short customer follow-up message when more information is needed.

## Business Value

Industrial RFQs often arrive with incomplete specs, vague product descriptions, or brand references that require manual review. This app helps reduce quote risk by making uncertainty visible before a salesperson selects a SKU.

It is useful for:

- Reducing bad quotes caused by missing technical details.
- Speeding up first-pass RFQ triage.
- Giving sales teams clear reasons behind suggested SKU matches.
- Creating consistent customer follow-up messages.
- Demonstrating how AI can support quoting decisions without fully automating risky approvals.

## Project Structure

```text
RFQ Confidence Copilot/
├── app.py
├── catalog.csv
├── requirements.txt
├── README.md
├── .gitignore
└── rfq_confidence_copilot/
    ├── config.py
    ├── data/
    │   └── catalog.py
    ├── matching/
    │   └── scoring.py
    ├── messaging/
    │   └── followup.py
    ├── services/
    │   └── extraction.py
    └── ui/
        └── sections.py
```

### Main Files

- `app.py`: Streamlit entry point and main app flow.
- `catalog.csv`: Sample product catalog used for SKU matching.
- `requirements.txt`: Python dependencies.
- `rfq_confidence_copilot/config.py`: Loads required environment settings.
- `rfq_confidence_copilot/services/extraction.py`: Sends RFQ emails to Groq and parses the JSON response.
- `rfq_confidence_copilot/matching/scoring.py`: Scores catalog rows against extracted RFQ fields.
- `rfq_confidence_copilot/messaging/followup.py`: Builds customer follow-up messages.
- `rfq_confidence_copilot/ui/sections.py`: Streamlit UI rendering helpers.

## Setup

### 1. Create a Virtual Environment

```bash
python -m venv .venv
```

Activate it:

```bash
.venv\Scripts\activate
```

On macOS or Linux:

```bash
source .venv/bin/activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure Environment Variables

Create a `.env` file in the project folder:

```env
GROQ_API_KEY=your_groq_api_key_here
GROQ_MODEL=your_groq_model_here
```

Example model names depend on the models available in your Groq account. Use the model name exactly as Groq provides it.

## Running the App

From the `RFQ Confidence Copilot` folder, run:

```bash
streamlit run app.py
```

The app opens in your browser. Paste an RFQ email, click `Analyze RFQ`, and review the extracted fields, confidence score, SKU matches, and suggested follow-up message.

## Catalog Format

The app expects `catalog.csv` to include these columns:

```text
sku,name,category,material,size_inches,pressure_rating,industry,description
```

Each row represents one product or SKU. Matching quality improves when descriptions include common customer wording, compatible brand names, industry use cases, and important product specs.

## How Confidence Works

The app calculates a score from catalog matches across:

- product type
- material
- size
- pressure rating
- industry
- brand or series mention
- general description similarity

The final recommendation also accounts for missing fields. A strong catalog match can still be routed to human review if the RFQ is missing important details.

## Recommended Actions

- `Auto-approve`: High-confidence match with enough information to proceed.
- `Needs human review`: Reasonable match, but still enough uncertainty for a person to check.
- `Ask customer follow-up`: Low confidence or missing details that should be clarified before quoting.

## Notes

- The app is designed as a decision-support tool, not a fully automated quoting system.
- Keep `.env` out of source control. The included `.gitignore` already excludes it.
- The sample catalog is small for demo purposes. A production version should use a larger catalog with cleaner SKU metadata and more domain-specific scoring rules.
