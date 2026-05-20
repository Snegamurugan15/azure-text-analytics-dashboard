# Azure Text Analytics API Project

This project demonstrates an enterprise NLP workflow using the Azure Text Analytics API pattern: sentiment analysis, named entity recognition, and language detection for customer feedback. Instead of another dashboard, the cleaned version is a Flask app with both a browser UI and a JSON API.

## Why Flask Here

The original project was about integrating an NLP service into a business workflow. A Flask API better represents that use case than a static dashboard because it can be embedded into CRM, ticketing, or customer-support systems.

## Features

- `POST /analyze` JSON endpoint.
- Browser form for manual testing.
- Azure Text Analytics integration through environment variables.
- Local fallback mode so reviewers can run the project without Azure credentials.

## Environment Variables

```powershell
$env:AZURE_TEXT_ENDPOINT="https://your-resource.cognitiveservices.azure.com/"
$env:AZURE_TEXT_KEY="your_key"
```

If these are not set, the app runs in local demo mode.

## Run

```powershell
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

## API Example

```powershell
curl -X POST http://127.0.0.1:5000/analyze `
  -H "Content-Type: application/json" `
  -d "{\"text\":\"The support response was excellent but the migration delay was frustrating.\"}"
```
