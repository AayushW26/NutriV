import os

html_content = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>NutriVision - Nutrition App</title>
    <link rel="stylesheet" href="styles.css">
    <script src="https://unpkg.com/html5-qrcode"></script>
    <script src="https://cdn.jsdelivr.net/npm/marked/marked.min.js"></script>
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0/css/all.min.css">
</head>
<body>
    <div id="background-blobs">
        <div class="blob blob-1"></div>
        <div class="blob blob-2"></div>
    </div>
    
    <nav class="glass-nav">
        <div class="nav-container">
            <h1 class="logo">Nutri<span>Vision</span></h1>
            <div class="nav-links">
                <a href="#login-section">Login</a>
                <a href="#scanner-section">Scanner</a>
                <a href="#chat-section">Assistant</a>
            </div>
        </div>
    </nav>

    <main>
        <!-- Login Section -->
        <section id="login-section" class="active glass-panel slide-up-anim">
            <div class="login-container">
                <h2>Welcome Back</h2>
                <p class="subtitle">Log in to track your nutrition</p>
                <form id="loginForm">
                    <div class="input-group">
                        <i class="fas fa-user"></i>
                        <input type="text" id="username" placeholder="Username" required>
                    </div>
                    <div class="input-group">
                        <i class="fas fa-lock"></i>
                        <input type="password" id="password" placeholder="Password" required>
                    </div>
                    <button type="submit" class="gradient-btn">Log In</button>
                    <a href="#" class="primary-link block-link">Forgot password?</a>
                </form>
            </div>
        </section>

        <!-- Barcode Scanner Section -->
        <section id="scanner-section" class="glass-panel">
            <div class="scanner-container">
                <h2>Barcode Scanner</h2>
                <p class="subtitle">Scan the barcode to view detailed product information.</p>
                <div id="reader" style="display: none;"></div>
                <div class="scanner-actions">
                    <button id="startScanBtn" class="gradient-btn"><i class="fas fa-camera"></i> Start Scan</button>
                    <button id="stopScanBtn" class="ghost-btn" style="display: none;">Stop Scan</button>
                </div>
            </div>
        </section>

        <!-- Product Details Section (Populated dynamically) -->
        <section id="product-section" class="glass-panel" style="display: none;">
            <div id="productResult"></div>
            <button id="logMealBtn" class="gradient-btn mt-4"><i class="fas fa-plus"></i> Add to Daily Log</button>
        </section>

        <!-- Chatbot Section -->
        <section id="chat-section" class="glass-panel">
            <h2>NutriVision Assistant</h2>
            <p class="subtitle">Ask about health benefits, alternatives, and scores.</p>
            <div class="chat-container">
                <div id="chatMessages" class="chat-messages">
                    <div class="chat-message bot-message slide-up-anim">
                        Hello! I'm NutriVision. Scan a product or ask me a nutrition question.
                    </div>
                </div>
                <div class="chat-input-area">
                    <input type="text" id="chatInput" placeholder="Ask something...">
                    <button id="chatSendBtn" class="gradient-btn icon-btn"><i class="fas fa-paper-plane"></i></button>
                </div>
            </div>
        </section>
    </main>

    <script src="nutrivision.js"></script>
</body>
</html>
"""

css_content = """@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap');

:root {
    --primary: #00b894; /* Teal/Green */
    --secondary: #0984e3; /* Blue */
    --bg-color: #f8f9fa; /* Light Gray */
    --surface-light: rgba(255, 255, 255, 0.6);
    --surface-solid: rgba(255, 255, 255, 0.85);
    --text-main: #333;
    --text-muted: #666;
    --glass-blur: blur(20px);
    --shadow-soft: 0 8px 32px rgba(31, 38, 135, 0.1);
    --shadow-inner: inset 0 2px 4px rgba(0, 0, 0, 0.05);
    --radius-soft: 15px;
    --radius-pill: 25px;
}

* {
    margin: 0;
    padding: 0;
    box-sizing: border-box;
    font-family: 'Plus Jakarta Sans', sans-serif;
}

body {
    background-color: var(--bg-color);
    color: var(--text-main);
    overflow-x: hidden;
    min-height: 100vh;
    position: relative;
}

/* Background Blobs for Glassmorphism */
#background-blobs {
    position: fixed;
    top: 0; left: 0; width: 100vw; height: 100vh;
    z-index: -1;
    overflow: hidden;
}
.blob {
    position: absolute;
    border-radius: 50%;
    filter: blur(80px);
    opacity: 0.5;
}
.blob-1 {
    top: -10%; left: -10%;
    width: 50vw; height: 50vw;
    background: var(--primary);
}
.blob-2 {
    bottom: -20%; right: -10%;
    width: 60vw; height: 60vw;
    background: var(--secondary);
}

/* Navigation */
.glass-nav {
    background: var(--surface-light);
    backdrop-filter: var(--glass-blur);
    -webkit-backdrop-filter: var(--glass-blur);
    border-bottom: 1px solid rgba(255, 255, 255, 0.3);
    position: sticky;
    top: 0;
    z-index: 100;
    padding: 15px 0;
}
.nav-container {
    max-width: 1200px;
    margin: 0 auto;
    padding: 0 20px;
    display: flex;
    justify-content: space-between;
    align-items: center;
}
.logo {
    font-size: 1.5rem;
    font-weight: 700;
    color: var(--text-main);
}
.logo span {
    color: var(--primary);
}
.nav-links a {
    text-decoration: none;
    color: var(--text-main);
    margin-left: 20px;
    font-weight: 500;
    transition: color 0.2s;
    position: relative;
}
.nav-links a:hover {
    color: var(--primary);
}
.nav-links a::after {
    content: ''; position: absolute; width: 100%; transform: scaleX(0); height: 2px;
    bottom: -4px; left: 0; background-color: var(--primary); transform-origin: bottom right;
    transition: transform 0.25s ease-out;
}
.nav-links a:hover::after {
    transform: scaleX(1); transform-origin: bottom left;
}

/* Typography & Layout */
main {
    max-width: 800px;
    margin: 40px auto;
    padding: 0 20px;
    display: flex;
    flex-direction: column;
    gap: 40px;
}
h2 {
    font-size: 2rem; color: var(--text-main); margin-bottom: 10px;
}
.subtitle {
    color: var(--text-muted); font-size: 1rem; margin-bottom: 25px;
}

/* Glass Panels */
.glass-panel {
    background: var(--surface-solid);
    backdrop-filter: var(--glass-blur);
    -webkit-backdrop-filter: var(--glass-blur);
    border: 1px solid rgba(255, 255, 255, 0.5);
    border-radius: var(--radius-soft);
    padding: 30px;
    box-shadow: var(--shadow-soft);
}

/* Inputs & Forms */
.input-group {
    position: relative;
    margin-bottom: 20px;
}
.input-group i {
    position: absolute;
    left: 20px; top: 50%; transform: translateY(-50%);
    color: rgba(0,0,0,0.4);
}
input[type="text"], input[type="password"] {
    width: 100%;
    padding: 15px 20px 15px 50px;
    background: rgba(255, 255, 255, 0.7);
    border: 1px solid rgba(255, 255, 255, 0.3);
    border-radius: var(--radius-pill);
    font-size: 1rem;
    box-shadow: var(--shadow-inner);
    transition: all 0.3s ease;
    backdrop-filter: blur(10px);
}
input::placeholder {
    color: rgba(0,0,0,0.4);
}
input:focus {
    outline: none;
    border-color: var(--primary);
    background: rgba(255, 255, 255, 1);
    box-shadow: 0 0 15px rgba(0, 184, 148, 0.2), var(--shadow-inner);
}

/* Buttons */
.gradient-btn {
    width: 100%;
    padding: 15px;
    font-size: 1.2rem;
    font-weight: 600;
    color: white;
    background: linear-gradient(135deg, var(--primary), var(--secondary));
    border: none;
    border-radius: var(--radius-pill);
    cursor: pointer;
    box-shadow: 0 4px 15px rgba(0, 0, 0, 0.2);
    transition: all 0.3s ease;
}
.gradient-btn:hover {
    transform: scale(1.05);
    background: linear-gradient(135deg, var(--secondary), var(--primary));
    box-shadow: 0 8px 25px rgba(0, 0, 0, 0.3);
}
.ghost-btn {
    width: 100%; padding: 15px; font-size: 1rem; font-weight: 600;
    color: var(--text-muted); background: transparent; border: 2px solid #ccc;
    border-radius: var(--radius-pill); cursor: pointer; transition: all 0.3s ease;
}
.ghost-btn:hover {
    border-color: var(--primary); color: var(--primary);
}
.icon-btn {
    width: auto; padding: 15px 25px; margin-left: 10px;
}

/* Links */
.primary-link {
    color: var(--primary);
    text-decoration: none;
    font-weight: 600;
    transition: color 0.2s;
}
.primary-link:hover {
    color: #009688;
    text-decoration: underline;
}
.block-link { display: block; text-align: center; margin-top: 15px; }

/* Product Details Page styling inside Scanner */
.product-header {
    text-align: center; margin-bottom: 20px;
}
.product-brand {
    font-size: 1.1rem; color: var(--text-muted);
}
.product-image-container {
    text-align: center; margin-bottom: 20px;
}
.product-image-container img {
    max-width: 250px; border-radius: var(--radius-soft); box-shadow: var(--shadow-soft);
}
.nutrient-grid {
    display: grid; grid-template-columns: repeat(auto-fit, minmax(130px, 1fr)); gap: 15px; margin-bottom: 25px;
}
.nutrient-pill {
    background: white; border-radius: var(--radius-pill); padding: 15px; text-align: center;
    box-shadow: 0 4px 15px rgba(0,0,0,0.03); border: 1px solid rgba(0,0,0,0.05);
}
.nutrient-pill .label {
    display: block; color: var(--text-muted); font-size: 0.85rem; margin-bottom: 5px; text-transform: uppercase; letter-spacing: 1px;
}
.nutrient-pill .value { font-weight: 700; font-size: 1.2rem; color: var(--primary); }

.ingredients-section {
    background: var(--bg-color); padding: 25px; border-radius: var(--radius-soft); margin-bottom: 20px;
}
.ingredients-section h3 {
    margin-bottom: 10px; color: var(--text-main); font-size: 1.2rem;
}
.ingredients-section p {
    color: var(--text-muted); line-height: 1.6; text-align: justify; font-size: 0.95rem;
}

.score-badge {
    display: inline-block; padding: 5px 15px; border-radius: var(--radius-pill); font-weight: 600; color: white; margin-top: 5px;
}
.score-good { background: var(--primary); }
.score-warn { background: #fdcb6e; color: #333; }
.score-bad { background: #d63031; }

.mt-4 { margin-top: 20px; }

/* Chatbot Area */
.chat-container {
    display: flex; flex-direction: column; gap: 20px;
}
.chat-messages {
    height: 350px; overflow-y: auto; padding: 10px; display: flex; flex-direction: column; gap: 15px;
    background: rgba(255,255,255,0.4); border-radius: var(--radius-soft);
}
.chat-message {
    padding: 15px 20px; border-radius: 20px; max-width: 80%; line-height: 1.5; font-size: 0.95rem; box-shadow: 0 2px 10px rgba(0,0,0,0.05);
}
.bot-message {
    background: white; color: var(--text-main); align-self: flex-start; border-bottom-left-radius: 5px;
}
.user-message {
    background: linear-gradient(135deg, var(--primary), var(--secondary)); color: white; align-self: flex-end; border-bottom-right-radius: 5px;
}
.chat-input-area {
    display: flex; gap: 10px; align-items: center;
}
.chat-input-area input {
    flex: 1; padding: 15px 20px; background: white; border: 1px solid rgba(0,0,0,0.1); border-radius: var(--radius-pill); outline: none; box-shadow: var(--shadow-inner);
}
.chat-input-area input:focus { border-color: var(--primary); }

/* Scanner Target */
#reader {
    border-radius: var(--radius-soft); overflow: hidden; box-shadow: var(--shadow-soft); border: none !important; margin-bottom: 20px;
}

/* Animations */
@keyframes slideInFromBottom {
    from { opacity: 0; transform: translateY(40px); }
    to { opacity: 1; transform: translateY(0); }
}
@keyframes fadeSlideUp {
    from { opacity: 0; transform: translateY(15px); }
    to { opacity: 1; transform: translateY(0); }
}

.slide-up-anim {
    animation: slideInFromBottom 0.6s cubic-bezier(0.16, 1, 0.3, 1) forwards;
}
.chat-message.slide-up-anim {
    animation: fadeSlideUp 0.3s ease-out forwards;
}

/* Responsiveness */
@media (max-width: 768px) {
    main { padding: 0 15px; margin: 20px auto; }
    .glass-panel { padding: 20px; }
    .nutrient-grid { grid-template-columns: 1fr 1fr; }
}
"""

js_content = """// NutriVision API & Interactive Logic
document.addEventListener("DOMContentLoaded", () => {
    const API_BASE = "http://127.0.0.1:8001";
    let scannedBarcode = null;

    // Login Form functionality
    const loginForm = document.getElementById("loginForm");
    if (loginForm) {
        loginForm.addEventListener("submit", (e) => {
            e.preventDefault();
            const user = document.getElementById("username").value;
            if (user) {
                alert("Welcome back, " + user + "!");
                document.getElementById("scanner-section").scrollIntoView({ behavior: 'smooth' });
            }
        });
    }

    // QR scanner logic
    const startScanBtn = document.getElementById("startScanBtn");
    const stopScanBtn = document.getElementById("stopScanBtn");
    const readerDiv = document.getElementById("reader");
    let html5QrCode = null;

    if (startScanBtn) {
        startScanBtn.addEventListener("click", () => {
            readerDiv.style.display = "block";
            startScanBtn.style.display = "none";
            stopScanBtn.style.display = "inline-block";
            html5QrCode = new Html5Qrcode("reader");
            
            html5QrCode.start(
                { facingMode: "environment" },
                { fps: 10, qrbox: { width: 250, height: 250 } },
                (decodedText) => {
                    scannedBarcode = decodedText;
                    stopScanner();
                    fetchProductDetails(decodedText);
                },
                (error) => { /* ignore normal scanning errors */ }
            );
        });
    }

    if (stopScanBtn) {
        stopScanBtn.addEventListener("click", stopScanner);
    }

    function stopScanner() {
        if (html5QrCode) {
            html5QrCode.stop().then(() => {
                readerDiv.style.display = "none";
                startScanBtn.style.display = "inline-block";
                stopScanBtn.style.display = "none";
            });
        }
    }

    function fetchProductDetails(barcode) {
        const productSection = document.getElementById("product-section");
        const resultDiv = document.getElementById("productResult");
        productSection.style.display = "block";
        
        resultDiv.innerHTML = `<p>Loading data for ${barcode}...</p>`;
        
        fetch(`${API_BASE}/food/lookup`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ barcode: barcode, query: null, user_id: null })
        })
        .then(res => res.json())
        .then(data => {
            if (data.item) {
                const i = data.item;
                const s = data.scores || {};
                
                // Color coat scores roughly
                let inrClass = "score-good";
                if (s.inr_score < 3 || s.inr_score > 7) inrClass = "score-warn";
                if (s.inr_score > 9) inrClass = "score-bad"; // arbitrary assignment for UI demo
                
                resultDiv.innerHTML = `
                    <div class="product-header">
                        <h2>${i.name || "Unknown Product"}</h2>
                        <div class="product-brand">${i.brand || "Generic Brand"}</div>
                    </div>
                    
                    <div class="nutrient-grid">
                        <div class="nutrient-pill">
                            <span class="label">Calories</span>
                            <span class="value">${i.calories_per_100g || 0}</span>
                            <span class="label" style="margin-top:5px; font-size:0.75rem;">kcal/100g</span>
                        </div>
                        <div class="nutrient-pill">
                            <span class="label">Protein</span>
                            <span class="value">${i.protein_g || 0}g</span>
                        </div>
                        <div class="nutrient-pill">
                            <span class="label">Carbs</span>
                            <span class="value">${i.carbs_g || 0}g</span>
                        </div>
                        <div class="nutrient-pill">
                            <span class="label">Fat</span>
                            <span class="value">${i.fat_g || 0}g</span>
                        </div>
                    </div>
                    
                    <div class="ingredients-section">
                        <h3>Ingredients</h3>
                        <p>${i.ingredients || "No ingredient data available. This is a fresh whole food or ingredients are not listed."}</p>
                    </div>
                    
                    <div class="nutrient-grid" style="grid-template-columns: 1fr 1fr;">
                        <div class="nutrient-pill">
                            <span class="label">INR Score</span>
                            <div class="score-badge ${inrClass}">${s.inr_score ?? '-'}</div>
                        </div>
                        <div class="nutrient-pill">
                            <span class="label">Additive Risk</span>
                            <div class="score-badge score-warn">${s.additive_risk_index ?? '-'}</div>
                        </div>
                    </div>
                `;
            } else {
                resultDiv.innerHTML = `<p>Item not found in database.</p>`;
            }
        })
        .catch(err => {
            resultDiv.innerHTML = `<p style="color:var(--primary);">Mocking data for ${barcode}: <br/><br/> Note: Backend API connection failed. Start the server on port 8001.</p>`;
        });
        
        productSection.scrollIntoView({ behavior: 'smooth' });
    }

    // Chatbot functionality
    const chatInput = document.getElementById("chatInput");
    const chatSendBtn = document.getElementById("chatSendBtn");
    const chatMessages = document.getElementById("chatMessages");

    function addChatMessage(text, sender) {
        const msgDiv = document.createElement("div");
        msgDiv.className = `chat-message ${sender}-message slide-up-anim`;
        
        if (sender === "user") {
            msgDiv.textContent = text;
        } else {
            msgDiv.innerHTML = marked.parse(text); // markdown support
        }
        
        chatMessages.appendChild(msgDiv);
        chatMessages.scrollTop = chatMessages.scrollHeight;
    }

    function handleChatSend() {
        const text = chatInput.value.trim();
        if (!text) return;
        
        addChatMessage(text, "user");
        chatInput.value = "";
        
        // Call FastAPI Backend RAG/LLM
        fetch(`${API_BASE}/rag/query`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ query: text, context: scannedBarcode ? `Product: ${scannedBarcode}` : "" })
        })
        .then(res => res.json())
        .then(data => {
            if (data.answer) addChatMessage(data.answer, "bot");
            else addChatMessage("Sorry, I could not process that request.", "bot");
        })
        .catch(err => {
            // Default demo response
            setTimeout(() => {
                addChatMessage("**Nutrition Tip!** Hydration is key. I couldn't reach the API, but I'm still here conceptually!", "bot");
            }, 500);
        });
    }

    if (chatSendBtn) {
        chatSendBtn.addEventListener("click", handleChatSend);
    }
    if (chatInput) {
        chatInput.addEventListener("keypress", (e) => {
            if (e.key === "Enter") handleChatSend();
        });
    }

    // Smooth scrolling for nav links
    document.querySelectorAll('.nav-links a').forEach(anchor => {
        anchor.addEventListener('click', function (e) {
            e.preventDefault();
            const targetId = this.getAttribute('href').substring(1);
            const targetEl = document.getElementById(targetId);
            if (targetEl) targetEl.scrollIntoView({ behavior: 'smooth' });
        });
    });
});
"""

with open('apps/web/index.html', 'w', encoding='utf-8') as f:
    f.write(html_content)

with open('apps/web/styles.css', 'w', encoding='utf-8') as f:
    f.write(css_content)

with open('apps/web/nutrivision.js', 'w', encoding='utf-8') as f:
    f.write(js_content)

if os.path.exists('apps/web/nutricheck.js'):
    os.remove('apps/web/nutricheck.js')
if os.path.exists('apps/web/app.js'):
    os.remove('apps/web/app.js')

print("UI rewrite completed successfully.")
