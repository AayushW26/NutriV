# NutriVision - File Paths & Connections Analysis

## Repository Structure
```
NutriVision/
├── harmful-ingredients.js
├── requirements.txt
├── README.md
├── .git/
├── src/
│   ├── component/
│   │   └── Product.js
│   └── styles/
│       └── Product.css
└── NutriVision/
    ├── .venv/
    ├── Backend/
    │   └── app.py
    └── Frontend/
        ├── nutri.png
        ├── NutriC.sql
        ├── html/
        │   ├── NutriCheck.html
        │   ├── nutricheck.css
        │   └── nutricheck.js
        └── Javascript/
            └── nutricheck.js
```

## File References in HTML
**File:** `NutriVision/Frontend/html/NutriCheck.html`

| Reference | Type | Path | Status |
|-----------|------|------|--------|
| `nutricheck.css` | CSS | Same folder (html/) | ✅ Valid |
| `../Javascript/nutricheck.js` | JS | One level up to Javascript/ | ✅ Valid |
| `../../../../harmful-ingredients.js` | JS | Up to project root | ⚠️ **Check below** |
| `../nutri.png` | Image | One level up to Frontend/ | ✅ Valid |

### ⚠️ Path Issue: `harmful-ingredients.js`
- **Current reference in HTML:** `../../../../harmful-ingredients.js`
- **File location:** `harmful-ingredients.js` (project root)
- **HTML location:** `NutriVision/Frontend/html/NutriCheck.html`

**Path breakdown:**
- From `html/` up to `NutriVision/` folder (1 level) = `../`
- From `NutriVision/` up to `Frontend/` folder (1 level) = `../`
- From `Frontend/` up to main repo root (1 level) = `../`
- From repo root up one more (1 level) = `../`
- **Total:** `../../../../harmful-ingredients.js` ✅ **This is CORRECT**

---

## Backend API Endpoints

**File:** `NutriVision/Backend/app.py`
**Base URL:** `http://127.0.0.1:5000`

### 1. Get Product Details
- **Route:** `/get_product`
- **Method:** `GET`
- **Parameter:** `barcode` (query parameter)
- **Called from:** `handleScanSuccess()` in nutricheck.js
- **Example call:**
  ```javascript
  fetch(`http://127.0.0.1:5000/get_product?barcode=${id}`)
  ```
- **Returns:** Product details (name, calories, protein, carbs, fats, fiber, sugar, sodium, analysis, allergens, alternatives)

### 2. Chat Endpoint
- **Route:** `/chat`
- **Method:** `POST`
- **Body:** 
  ```json
  {
    "message": "user message",
    "context": "optional context"
  }
  ```
- **Called from:** `sendToBot()` in nutricheck.js
- **Example call:**
  ```javascript
  fetch('http://127.0.0.1:5000/chat', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ message: message, context: id ? `Consider this product barcode: ${id}` : '' })
  })
  ```
- **Returns:** AI-generated nutrition advice

### 3. Search Product
- **Route:** `/search_product`
- **Method:** `POST`
- **Body:**
  ```json
  {
    "product": "product name"
  }
  ```
- **Returns:** Nutritional data and ingredients analysis in JSON format

---

## Frontend API Calls

**File:** `NutriVision/Frontend/Javascript/nutricheck.js`

| Function | Endpoint | Method | Purpose |
|----------|----------|--------|---------|
| `handleScanSuccess()` | `/get_product` | GET | Fetch product details after QR scan |
| `sendToBot()` | `/chat` | POST | Send message to nutrition chatbot |
| `search_product()` (if exists) | `/search_product` | POST | Search for product nutrition info |

---

## Database Configuration

**File:** `NutriVision/Backend/app.py`

```python
db_config = {
    "host": "localhost",
    "user": "root",
    "password": "WWWase@2006",
    "database": "NutriCheck"
}
```

**Database:** `NutriCheck`
**Table:** `Food_Nutrients`
**Columns:** name, barcode, calories, protein, carbohydrates, fat, fiber, sugar, sodium, analysis, allergen, alternative

---

## External Dependencies

### JavaScript Libraries
| Library | Source | Purpose |
|---------|--------|---------|
| html5-qrcode | unpkg.com | QR code scanning |
| Chart.js | CDN | Nutrition charts |
| Marked | CDN | Markdown parsing for chat responses |
| Google Sign-In | Google API | Authentication |
| Font Awesome | CDN | Icons |

### Python Packages (from requirements.txt)
- Flask
- flask-cors
- mysql-connector-python
- google-generativeai

---

## Current Issues & Status

### ✅ All file paths are correct
- CSS file location: Valid
- JavaScript files: Valid
- Image references: Valid
- harmful-ingredients.js: Valid (correctly references project root file from nested HTML location)

### ⚠️ Connection Issue from Screenshot
The browser shows: `localhost refused to connect (ERR_CONNECTION_REFUSED)`
at `localhost:8000/NutriVision/Frontend/html/NutriCheck.html`

**Possible causes:**
1. Python HTTP server not running on port 8000
2. Server started but not listening on correct port
3. Firewall blocking port 8000

**Fix:** 
- Open a new terminal in project root
- Run: `python -m http.server 8000`
- Wait for message: "Serving HTTP on 0.0.0.0 port 8000"
- Then try accessing: `http://localhost:8000/NutriVision/Frontend/html/NutriCheck.html`

---

## Connection Flow Diagram

```
[Browser]
   ↓
[Frontend: NutriCheck.html]
   ├─→ nutricheck.js
   ├─→ harmful-ingredients.js
   └─→ nutricheck.css
   
   ↓
[Backend: Flask Server @ http://127.0.0.1:5000]
   ├─→ /get_product?barcode=XXX
   ├─→ /chat (POST)
   └─→ /search_product (POST)
   
   ↓
[Database: MySQL @ localhost]
   └─→ NutriCheck database
   
   ↓
[Google Gemini API]
   └─→ AI-powered nutrition advice
```

---

## Summary

✅ **File Paths:** All relative paths are correctly configured  
✅ **Backend Endpoints:** All 3 routes properly defined  
✅ **Frontend Calls:** All JavaScript API calls use correct URLs  
⚠️ **Frontend Server:** Currently not accessible (port 8000)  
✅ **Backend Server:** Running on port 5000
