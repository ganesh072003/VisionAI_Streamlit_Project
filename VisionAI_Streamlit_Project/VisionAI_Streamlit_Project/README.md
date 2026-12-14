# VisionAI — Streamlit Image Understanding App

A Python + Streamlit application using Groq that lets you:
- Upload an image (PNG, JPG, JPEG, WEBP)
- Capture a photo using your webcam/mobile camera
- Ask a question about the image
- Get an explanation in Simple English, Hindi, Hinglish, Marathi, Telugu, or Odia
- Ask follow-up questions about the analyzed image
- Choose short, balanced, or detailed answers
- Download the analysis as a TXT file

## 1. Requirements
- Windows 10/11, macOS, or Linux
- Python 3.10 or newer
- Internet connection
- A Groq API key

## 2. Create a Groq API key
1. Open https://console.groq.com/keys
2. Sign in to your Groq account.
3. Create and copy an API key.
4. In this project folder, make a copy of `.env.example` and rename it to `.env`.
5. Open `.env` and replace `PASTE_YOUR_GROQ_API_KEY_HERE` with your key.

The default model is `qwen/qwen3.8-27b`. It accepts image and text inputs on Groq. You can change `GROQ_MODEL` in `.env` if needed.

**Important:** Model access, pricing, and rate limits depend on your Groq account. Never share your API key or commit `.env` to GitHub.

## 3. Run on Windows (PowerShell)
Open PowerShell in this folder and run:

```powershell
py -3.10 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
streamlit run app.py
```

If PowerShell blocks activation, use Command Prompt:

```bat
py -3.10 -m venv .venv
.venv\Scripts\activate.bat
python -m pip install --upgrade pip
pip install -r requirements.txt
streamlit run app.py
```

Streamlit will open a local browser tab, usually at http://localhost:8501.

## 4. Camera permission
- On a laptop, allow camera access in your browser when prompted.
- On a phone, open the app using a supported mobile browser and allow camera access.
- Camera access generally requires localhost or HTTPS. It may not work from an insecure remote HTTP URL.

## 5. Troubleshooting
**API key missing:** Confirm the file is named `.env` (not `.env.txt`), is beside `app.py`, and contains `GROQ_API_KEY`.

**Quota / rate-limit error:** Check your Groq account limits and model availability.

**Model not found / access denied:** Check model availability for your account. Set `GROQ_MODEL` to an image-capable model available to your account.

**Camera not opening:** Check browser site permissions and use localhost or HTTPS.

**Package errors:** Use Python 3.10+ and reinstall with `pip install -r requirements.txt`.

## 6. Project structure
```text
VisionAI_Streamlit_Project/
├── app.py
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## Privacy note
Images are sent to Groq's API for analysis. Do not upload confidential, highly sensitive, or personal images unless you are comfortable with the provider's applicable data terms.
