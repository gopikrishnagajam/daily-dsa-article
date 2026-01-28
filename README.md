# Daily DSA Article Generator (AI-Powered)

A tiny, AI-first pipeline that creates a polished, one‑page DSA article every run and sends it to your inbox. It’s designed to be simple, repeatable, and cloud-ready.

## Why it’s great with AI
- **Instant expertise**: AI generates clear explanations, terms, examples, and a step‑by‑step solution.
- **Consistent quality**: Every run follows the same structure, so the output stays crisp and readable.
- **Effortless iteration**: Swap topics, formats, or tone by editing a single prompt.
- **Built fast**: No heavy backend—just a lean script powered by the Gemini API.

## What it does
- Picks a fresh DSA topic while avoiding recent repeats.
- Generates a one‑page article (clean HTML for email, Markdown for console).
- Sends via Gmail SMTP.
- Persists topic history to GCS (so it won’t repeat across Cloud Run executions).

## Quick start (local)
Create `.env.local`:
```env
GOOGLE_API_KEY=your_key_here
SMTP_SENDER=your_gmail@example.com
SMTP_RECIPIENT=your_gmail@example.com
SMTP_APP_PASSWORD=your_app_password
```

Install dependencies:
```cmd
pip install -r requirements.txt
```

Run:
```cmd
python script.py
```

## Cloud Run (GCP)
This repo is ready for Cloud Run Jobs + Cloud Scheduler. The Dockerfile and `requirements.txt` are included.  
Set secrets in Secret Manager and deploy with `gcloud run jobs deploy`.

## Customization ideas
- Change the topic list in `script.py`.
- Adjust article length/tone by editing the prompt.
- Switch email provider if needed (SendGrid, Mailgun, etc.).

## Files
- `script.py` — main generator + email sender
- `Dockerfile` — Cloud Run container
- `requirements.txt` — dependencies
- `.env.local` — local secrets (not committed)
