# CV-Generator

A Flask application for creating and downloading professional CVs, with optional AI-assisted CV improvements and job-specific cover letters.

## Features

- CV builder with multiple themes and PDF downloads
- Automatic professional summary generation
- AI suggestions to improve a CV, optionally tailored to a target role
- AI cover letters based on the CV, job title, job description, and extra instructions
- Review and edit AI-suggested CV content before applying it
- Locally saved CV history in the browser

## Run locally

Create and activate the Python 3.15 project environment, install dependencies, and start the app in PowerShell:

```powershell
py -3.15 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

AI writing uses the Google Gemini API. Create a Gemini API key in Google AI Studio and set it in the environment before starting the app:

```powershell
$env:GEMINI_API_KEY = "your-api-key"
python app.py
```

The default model is `gemini-3.6-flash`. To use another Gemini model, set `GEMINI_MODEL`. Configure these values in your hosting provider's environment settings for deployment; do not put API keys in source code or commit them.

AI features send the CV details and, when provided, the job details to Google Gemini. Google may charge for API use. Without `GEMINI_API_KEY`, the rest of the CV builder works, but AI writing is unavailable.
