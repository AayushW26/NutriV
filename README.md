# Nutrivision

Nutrivision is a nutritional scanner and info app with a Flask backend and a browser-based frontend.

## Prerequisites

- Python 3.9+ installed and available on your PATH
- pip installed (usually comes with Python)
- MySQL Server running locally

> Optional but recommended: create the `NutriCheck` database using the SQL script at
> `asep new avatar/ASEP-Project/Frontend/NutriC.sql`.

## 1. Install Python dependencies

From the project root (this folder):

```bash
cd "c:\Dek2\Nutrivision\Nutricheck"
pip install -r requirements.txt
```

## 2. Configure the backend

Backend code lives in `asep new avatar/ASEP-Project/Backend/app.py`.

1. Open `app.py` and set `GOOGLE_API_KEY` to your own Gemini API key.
2. Make sure the MySQL connection details in `db_config` match your local MySQL setup
	(host, user, password, and database name).

Then start the Flask server:

```bash
cd "asep new avatar/ASEP-Project/Backend"
python app.py
```

By default the backend will run on `http://127.0.0.1:5000`.

## 3. Run the frontend

The main frontend file is:

`asep new avatar/ASEP-Project/Frontend/html/NutriCheck.html`

You have two simple options to serve it:

### Option A: VS Code Live Server (recommended)

1. Install the **Live Server** extension in VS Code.
2. Open `NutriCheck.html` in the editor.
3. Right‑click the file and choose **"Open with Live Server"**.

### Option B: Simple Python HTTP server

From the project root:

```bash
cd "c:\Dek2\Nutrivision\Nutricheck"
python -m http.server 8000
```

Then open this URL in your browser:

```
http://localhost:8000/asep%20new%20avatar/ASEP-Project/Frontend/html/NutriCheck.html
```

> Make sure the Flask backend (step 2) is running before using the scanner
> or chat features, since the frontend calls `http://127.0.0.1:5000`.

## 4. Quick start

1. Install dependencies: `pip install -r requirements.txt`
2. Start backend: `python app.py` from the `Backend` folder
3. Serve `NutriCheck.html` via Live Server or `python -m http.server`
4. Open the page in your browser and start scanning/searching
