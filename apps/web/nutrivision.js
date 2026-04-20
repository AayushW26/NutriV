// NutriVision API & Interactive Logic
document.addEventListener("DOMContentLoaded", () => {
    const API_BASE = "http://127.0.0.1:5000";
    const STORAGE_USER_KEY = "nutrivision_user";

    let scannedBarcode = null;
    let latestProduct = null;

    const landingView = document.getElementById("landing-view");
    const dashboardView = document.getElementById("dashboard-view");
    const homeLoginForm = document.getElementById("homeLoginForm");
    const logoutBtn = document.getElementById("logoutBtn");

    window.currentUserId = null;

    function showDashboard() {
        if (landingView) landingView.classList.add("hidden-spa");
        if (dashboardView) dashboardView.style.display = "block";
    }

    function showLanding() {
        if (dashboardView) dashboardView.style.display = "none";
        if (landingView) landingView.classList.remove("hidden-spa");
    }

    async function apiJson(url, options = {}) {
        const response = await fetch(url, options);
        const data = await response.json();
        if (!response.ok) {
            throw new Error(data.error || "Request failed");
        }
        return data;
    }

    function setCurrentUser(username) {
        window.currentUserId = username;
        if (username) {
            localStorage.setItem(STORAGE_USER_KEY, username);
        }
    }

    function clearCurrentUser() {
        window.currentUserId = null;
        localStorage.removeItem(STORAGE_USER_KEY);
    }

    function populateProfileFromUser(user) {
        if (!user) return;

        if (user.weight_kg) document.getElementById("weight").value = user.weight_kg;
        if (user.height_cm) document.getElementById("height").value = user.height_cm;
        if (user.age) document.getElementById("age").value = user.age;
        if (user.gender) document.getElementById("gender").value = user.gender;
        if (user.activity_level) document.getElementById("activity_level").value = user.activity_level;
        if (user.primary_goal) document.getElementById("goal").value = user.primary_goal;

        if (user.target_calories) {
            document.getElementById("targetsDisplay").style.display = "block";
            document.getElementById("targetCalories").innerText = user.target_calories;
            document.getElementById("targetProtein").innerText = user.target_protein || 0;
            document.getElementById("targetCarbs").innerText = user.target_carbs || 0;
            document.getElementById("targetFat").innerText = user.target_fat || 0;
        }
    }

    function updateSummaryUI(summaryData) {
        const totals = (summaryData && summaryData.totals) || {};
        const targets = (summaryData && summaryData.targets) || {};
        const alertsEl = document.getElementById("dailyStatusAlerts");

        document.getElementById("sumCalories").innerText = Math.round(totals.calories || 0);
        document.getElementById("sumProtein").innerText = Math.round(totals.protein || 0);
        document.getElementById("sumCarbs").innerText = Math.round(totals.carbs || 0);
        document.getElementById("sumFat").innerText = Math.round(totals.fat || 0);

        const targetText = document.getElementById("targetVsActualText");
        if (!targetText) return;

        if (alertsEl) alertsEl.innerHTML = "";

        if (targets.calories || targets.protein || targets.carbs || targets.fat) {
            const caloriesDiff = Math.round((targets.calories || 0) - (totals.calories || 0));
            const proteinDiff = Math.round((targets.protein || 0) - (totals.protein || 0));
            const carbsDiff = Math.round((targets.carbs || 0) - (totals.carbs || 0));
            const fatDiff = Math.round((targets.fat || 0) - (totals.fat || 0));
            targetText.innerText = `Items logged: ${totals.items_logged || 0} | Remaining calories: ${caloriesDiff} | Remaining protein: ${proteinDiff}g | Remaining carbs: ${carbsDiff}g | Remaining fat: ${fatDiff}g`;

            if (alertsEl) {
                const alerts = [];

                if ((targets.calories || 0) > 0 && (totals.calories || 0) > (targets.calories || 0)) {
                    alerts.push('<div class="status-alert bad">Bad - You need to reduce calories today.</div>');
                }
                if ((targets.carbs || 0) > 0 && (totals.carbs || 0) > (targets.carbs || 0)) {
                    alerts.push('<div class="status-alert bad">Bad - You need to reduce carbs today.</div>');
                }
                if ((targets.fat || 0) > 0 && (totals.fat || 0) > (targets.fat || 0)) {
                    alerts.push('<div class="status-alert bad">Bad - You need to reduce fat today.</div>');
                }
                if ((targets.protein || 0) > 0 && (totals.protein || 0) >= (targets.protein || 0)) {
                    alerts.push('<div class="status-alert good">Good - Protein requirement exceeded for today.</div>');
                }

                alertsEl.innerHTML = alerts.join("");
            }
        } else {
            targetText.innerText = "Set your profile targets to see remaining macros and calories.";
        }
    }

    function hideMealMacroChart() {
        const card = document.getElementById("mealMacroChartCard");
        if (card) {
            card.style.display = "none";
        }
    }

    function showMealMacroChart(meal) {
        const card = document.getElementById("mealMacroChartCard");
        const pie = document.getElementById("mealMacroPie");
        const mealTitle = document.getElementById("selectedMealTitle");
        const mealMeta = document.getElementById("selectedMealMeta");
        const pctProteinEl = document.getElementById("macroPctProtein");
        const pctCarbsEl = document.getElementById("macroPctCarbs");
        const pctFatEl = document.getElementById("macroPctFat");
        if (!card || !pie || !mealTitle || !mealMeta || !pctProteinEl || !pctCarbsEl || !pctFatEl) return;

        const protein = Math.max(0, Number(meal.protein || 0));
        const carbs = Math.max(0, Number(meal.carbs || 0));
        const fat = Math.max(0, Number(meal.fat || 0));
        const calories = Math.max(0, Number(meal.calories || 0));

        const proteinCal = protein * 4;
        const carbsCal = carbs * 4;
        const fatCal = fat * 9;
        const macroCalories = proteinCal + carbsCal + fatCal;

        const proteinPct = macroCalories > 0 ? (proteinCal / macroCalories) * 100 : 0;
        const carbsPct = macroCalories > 0 ? (carbsCal / macroCalories) * 100 : 0;
        const fatPct = macroCalories > 0 ? (fatCal / macroCalories) * 100 : 0;

        const pDeg = (proteinPct / 100) * 360;
        const cDeg = (carbsPct / 100) * 360;
        const endCarbs = pDeg + cDeg;
        pie.style.background = `conic-gradient(#10b981 0deg ${pDeg}deg, #f59e0b ${pDeg}deg ${endCarbs}deg, #ef4444 ${endCarbs}deg 360deg)`;

        mealTitle.innerText = `Selected meal: ${meal.foodName || "Food item"}`;
        mealMeta.innerText = `Calories: ${Math.round(calories)} kcal | Protein: ${Math.round(protein)}g | Carbs: ${Math.round(carbs)}g | Fat: ${Math.round(fat)}g`;
        pctProteinEl.innerText = `${proteinPct.toFixed(1)}%`;
        pctCarbsEl.innerText = `${carbsPct.toFixed(1)}%`;
        pctFatEl.innerText = `${fatPct.toFixed(1)}%`;

        card.style.display = "block";
        card.scrollIntoView({ behavior: "smooth", block: "nearest" });
    }

    function updateMealHistoryUI(items) {
        const list = document.getElementById("mealHistoryList");
        if (!list) return;

        hideMealMacroChart();

        if (!items || !items.length) {
            list.innerHTML = '<div class="meal-history-item"><div class="meal-history-meta">No meals logged yet.</div></div>';
            return;
        }

        const groupedByDay = new Map();
        items.forEach((item) => {
            const consumedDate = item.consumed_at ? new Date(item.consumed_at) : null;
            const hasValidDate = consumedDate && !Number.isNaN(consumedDate.getTime());
            const dayLabel = hasValidDate
                ? consumedDate.toLocaleDateString(undefined, {
                    weekday: "short",
                    year: "numeric",
                    month: "short",
                    day: "numeric",
                })
                : "Unknown Date";

            if (!groupedByDay.has(dayLabel)) {
                groupedByDay.set(dayLabel, []);
            }
            groupedByDay.get(dayLabel).push(item);
        });

        list.innerHTML = Array.from(groupedByDay.entries())
            .map(([dayLabel, dayItems]) => {
                const mealCards = dayItems
                    .map((item) => {
                        const consumedDate = item.consumed_at ? new Date(item.consumed_at) : null;
                        const consumedTime = consumedDate && !Number.isNaN(consumedDate.getTime())
                            ? consumedDate.toLocaleTimeString(undefined, { hour: "2-digit", minute: "2-digit" })
                            : "Unknown time";

                        return `
                            <div class="meal-history-item" data-meal-id="${item.id}" data-protein="${Number(item.protein || 0)}" data-carbs="${Number(item.carbs || 0)}" data-fat="${Number(item.fat || 0)}" data-calories="${Number(item.calories || 0)}">
                                <div class="meal-history-title">${item.food_name || "Food item"}</div>
                                <div class="meal-history-meta">
                                    Servings: ${Number(item.servings || 0).toFixed(2)} | Calories: ${Math.round(item.calories || 0)}
                                </div>
                                <div class="meal-history-meta">
                                    P: ${Math.round(item.protein || 0)}g | C: ${Math.round(item.carbs || 0)}g | F: ${Math.round(item.fat || 0)}g
                                </div>
                                <div class="meal-history-meta">Time: ${consumedTime}</div>
                                <div class="meal-history-actions">
                                    <button type="button" class="meal-delete-btn" data-meal-id="${item.id}">Delete</button>
                                </div>
                            </div>
                        `;
                    })
                    .join("");

                return `
                    <div class="meal-history-day-group">
                        <div class="meal-history-day-title">${dayLabel}</div>
                        <div class="meal-history-day-items">${mealCards}</div>
                    </div>
                `;
            })
            .join("");
    }

    async function refreshDailyLog() {
        if (!window.currentUserId) return;

        try {
            const [summary, history] = await Promise.all([
                apiJson(`${API_BASE}/daily_summary?username=${encodeURIComponent(window.currentUserId)}`),
                apiJson(`${API_BASE}/meal_history?username=${encodeURIComponent(window.currentUserId)}&limit=50`),
            ]);

            updateSummaryUI(summary);
            updateMealHistoryUI(history.items || []);
        } catch (err) {
            console.warn("Failed to refresh daily log", err);
        }
    }

    const mealHistoryList = document.getElementById("mealHistoryList");
    if (mealHistoryList) {
        mealHistoryList.addEventListener("click", async (event) => {
            const deleteBtn = event.target.closest(".meal-delete-btn");
            if (deleteBtn) {
                if (!window.currentUserId) {
                    alert("Please log in first.");
                    return;
                }

                const mealId = Number(deleteBtn.dataset.mealId || 0);
                if (!Number.isFinite(mealId) || mealId <= 0) {
                    alert("Invalid meal id.");
                    return;
                }

                const shouldDelete = window.confirm("Delete this meal from your log?");
                if (!shouldDelete) return;

                const originalLabel = deleteBtn.innerText;
                deleteBtn.disabled = true;
                deleteBtn.innerText = "Deleting...";

                try {
                    await apiJson(`${API_BASE}/delete_meal`, {
                        method: "POST",
                        headers: { "Content-Type": "application/json" },
                        body: JSON.stringify({
                            username: window.currentUserId,
                            meal_id: mealId,
                        }),
                    });

                    await refreshDailyLog();
                } catch (err) {
                    console.error("Delete meal failed", err);
                    alert("Could not delete meal. Please try again.");
                } finally {
                    deleteBtn.disabled = false;
                    deleteBtn.innerText = originalLabel;
                }
                return;
            }

            const mealCard = event.target.closest(".meal-history-item[data-meal-id]");
            if (!mealCard) return;

            mealHistoryList.querySelectorAll(".meal-history-item.active").forEach((el) => el.classList.remove("active"));
            mealCard.classList.add("active");

            const titleEl = mealCard.querySelector(".meal-history-title");
            showMealMacroChart({
                foodName: titleEl ? titleEl.innerText : "Food item",
                calories: Number(mealCard.dataset.calories || 0),
                protein: Number(mealCard.dataset.protein || 0),
                carbs: Number(mealCard.dataset.carbs || 0),
                fat: Number(mealCard.dataset.fat || 0),
            });
        });
    }

    // Landing login form functionality
    if (homeLoginForm) {
        homeLoginForm.addEventListener("submit", async (e) => {
            e.preventDefault();
            const user = document.getElementById("username").value;
            if (user) {
                try {
                    const data = await apiJson(`${API_BASE}/login`, {
                        method: "POST",
                        headers: { "Content-Type": "application/json" },
                        body: JSON.stringify({ username: user }),
                    });

                    if (data.success && data.user) {
                        setCurrentUser(user);
                        showDashboard();
                        populateProfileFromUser(data.user);
                        await refreshDailyLog();

                        alert("Welcome back, " + user + "!");
                        document.getElementById("profile-section").scrollIntoView({ behavior: "smooth" });
                    }
                } catch (err) {
                    console.error("Login failed:", err);
                    alert("Backend connection failed.");
                }
            }
        });
    }

    if (logoutBtn) {
        logoutBtn.addEventListener("click", (e) => {
            e.preventDefault();
            clearCurrentUser();
            showLanding();
            window.scrollTo({ top: 0, behavior: "smooth" });
        });
    }

    // Restore previous user session
    const savedUser = localStorage.getItem(STORAGE_USER_KEY);
    if (savedUser) {
        apiJson(`${API_BASE}/login`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ username: savedUser }),
        })
            .then((data) => {
                if (data.success && data.user) {
                    setCurrentUser(savedUser);
                    showDashboard();
                    populateProfileFromUser(data.user);
                    return refreshDailyLog();
                }
                clearCurrentUser();
                showLanding();
                return null;
            })
            .catch(() => {
                clearCurrentUser();
                showLanding();
            });
    } else {
        showLanding();
    }

    // Profile Form functionality (Local calculation instead of mock endpoint)
    const profileForm = document.getElementById("profileForm");
    if (profileForm) {
        profileForm.addEventListener("submit", async (e) => {
            e.preventDefault();
            if (!window.currentUserId) {
                alert("Please log in first!");
                return;
            }

            const weight = parseFloat(document.getElementById('weight').value); 
            const height = parseFloat(document.getElementById('height').value); 
            const age = parseInt(document.getElementById('age').value);
            const gender = document.getElementById('gender').value;
            const goal = document.getElementById('goal').value;
            const activity_level = document.getElementById('activity_level').value;

            // BMR Calculation (Mifflin-St Jeor)
            let bmr;
            if(gender === "male") {
                bmr = (10 * weight) + (6.25 * height) - (5 * age) + 5;
            } else {
                bmr = (10 * weight) + (6.25 * height) - (5 * age) - 161;
            }

            // Activity Multipliers
            const multipliers = {
                "sedentary": 1.2,
                "lightly_active": 1.375,
                "moderately_active": 1.55,
                "very_active": 1.725
            };
            let tdee = bmr * (multipliers[activity_level] || 1.2);

            // Goal Adjustment
            let targetCalories = tdee;
            if(goal === "lose_weight") targetCalories -= 500;
            if(goal === "build_muscle") targetCalories += 300;

            // Macros Defaults Breakdown
            let protein = Math.round(weight * 2);
            let fat = Math.round(weight * 0.8);
            let carbCals = targetCalories - (protein * 4) - (fat * 9);
            let carbs = Math.max(0, Math.round(carbCals / 4));

            document.getElementById('targetsDisplay').style.display = 'block';
            document.getElementById('targetCalories').innerText = Math.round(targetCalories);
            document.getElementById('targetProtein').innerText = protein;
            document.getElementById('targetCarbs').innerText = carbs;
            document.getElementById('targetFat').innerText = fat;

            // Save back to DB
            try {
                await apiJson(`${API_BASE}/update_profile`, {
                    method: "POST",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify({
                        username: window.currentUserId,
                        age: age, weight_kg: weight, height_cm: height, gender: gender,
                        activity_level: activity_level, primary_goal: goal,
                        target_calories: Math.round(targetCalories),
                        target_protein: protein, target_carbs: carbs, target_fat: fat
                    })
                });
                await refreshDailyLog();
                alert("Profile and daily targets safely saved to your database!");
            } catch (err) {
                console.error("Profile update failed", err);
                alert("Failed to save profile to backend.");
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
            }).catch(() => {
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

        fetch(`${API_BASE}/get_product?barcode=${encodeURIComponent(barcode)}`)
        .then(res => res.json())
        .then(data => {
            if (data.name && !data.error) {
                data.carbs = data.carbs !== undefined ? data.carbs : data.carbohydrates;
                latestProduct = data;
                const i = data;
                const analysisText = typeof i.ingredients_analysis === "string"
                    ? i.ingredients_analysis
                    : JSON.stringify(i.ingredients_analysis || {}, null, 2);

                // Show product card
                resultDiv.innerHTML = `
                    <div class="product-header">
                        <h2>${i.name}</h2>
                        <div class="product-brand">Barcode: ${barcode}</div>
                    </div>

                    <div class="nutrient-grid">
                        <div class="nutrient-pill">
                            <span class="label">Calories</span>
                            <span class="value">${i.calories}</span>
                            <span class="label" style="margin-top:5px; font-size:0.75rem;">kcal</span>
                        </div>
                        <div class="nutrient-pill">
                            <span class="label">Protein</span>
                            <span class="value">${i.protein}g</span>
                        </div>
                        <div class="nutrient-pill">
                            <span class="label">Carbs</span>
                            <span class="value">${i.carbs}g</span>
                        </div>
                        <div class="nutrient-pill">
                            <span class="label">Fat</span>
                            <span class="value">${i.fat}g</span>
                        </div>
                        <div class="nutrient-pill">
                            <span class="label">Fiber</span>
                            <span class="value">${i.fiber}g</span>
                        </div>
                        <div class="nutrient-pill">
                            <span class="label">Sugar</span>
                            <span class="value">${i.sugar}g</span>
                        </div>
                        <div class="nutrient-pill">
                            <span class="label">Sodium</span>
                            <span class="value">${i.sodium}mg</span>
                        </div>
                    </div>

                    <div class="ingredients-section" style="margin-top: 15px;">
                        <h3>Health Analysis</h3>
                        <div style="background: rgba(255,255,255,0.05); padding: 15px; border-radius: 8px;">
                            ${analysisText ? analysisText.replace(/\n/g, '<br/>') : 'No analysis available.'}
                        </div>
                    </div>
                `;
            } else {
                latestProduct = null;
                resultDiv.innerHTML = `<p>Item not found in database or error.</p>`;
            }
        })
        .catch(err => {
            latestProduct = null;
            resultDiv.innerHTML = `<p style="color:var(--primary);">Failed to fetch data for ${barcode}. <br/>Make sure Flask server is running on port 5000.</p>`;
        });

        productSection.scrollIntoView({ behavior: 'smooth' });
    }

    const logMealBtn = document.getElementById("logMealBtn");
    if (logMealBtn) {
        logMealBtn.addEventListener("click", async () => {
            if (!window.currentUserId) {
                alert("Please log in first.");
                return;
            }
            if (!latestProduct && !scannedBarcode) {
                alert("Scan a product before logging a meal.");
                return;
            }

            const servingsInput = document.getElementById("mealServingsInput");
            const servings = servingsInput ? Number(servingsInput.value || 1) : 1;

            if (!Number.isFinite(servings) || servings <= 0) {
                alert("Please enter a valid servings value.");
                return;
            }

            try {
                await apiJson(`${API_BASE}/log_meal`, {
                    method: "POST",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify({
                        username: window.currentUserId,
                        barcode: scannedBarcode || latestProduct?.barcode,
                        food_name: latestProduct?.name,
                        servings: servings,
                        calories: latestProduct?.calories,
                        protein: latestProduct?.protein,
                        carbs: latestProduct?.carbs,
                        fat: latestProduct?.fat,
                    }),
                });

                await refreshDailyLog();
                alert("Meal added to daily log.");
            } catch (err) {
                console.error("Log meal failed", err);
                alert("Could not log meal. Please ensure backend is running.");
            }
        });
    }

    const manualLogMealBtn = document.getElementById("manualLogMealBtn");
    const logPreviewMealBtn = document.getElementById("logPreviewMealBtn");

    async function logManualMeal() {
        if (!window.currentUserId) {
            alert("Please log in first.");
            return;
        }

        const foodName = (document.getElementById("manualFoodName")?.value || "").trim();
        const servings = Number(document.getElementById("manualServings")?.value || 1);
        const calories = Number(document.getElementById("manualCalories")?.value || 0);
        const protein = Number(document.getElementById("manualProtein")?.value || 0);
        const carbs = Number(document.getElementById("manualCarbs")?.value || 0);
        const fat = Number(document.getElementById("manualFat")?.value || 0);
        const consumedAtRaw = (document.getElementById("manualConsumedAt")?.value || "").trim();

        if (!foodName) {
            alert("Please enter a meal name.");
            return;
        }
        if (!Number.isFinite(servings) || servings <= 0) {
            alert("Please enter valid servings.");
            return;
        }

        let consumedAt = null;
        if (consumedAtRaw) {
            const parsed = new Date(consumedAtRaw);
            if (Number.isNaN(parsed.getTime())) {
                alert("Please enter a valid date and time.");
                return;
            }
            consumedAt = parsed.toISOString();
        }

        await apiJson(`${API_BASE}/log_meal`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                username: window.currentUserId,
                food_name: foodName,
                servings,
                calories,
                protein,
                carbs,
                fat,
                consumed_at: consumedAt,
            }),
        });

        await refreshDailyLog();
        alert("Meal added to daily log.");

        document.getElementById("manualFoodName").value = "";
        document.getElementById("manualCalories").value = "";
        document.getElementById("manualProtein").value = "";
        document.getElementById("manualCarbs").value = "";
        document.getElementById("manualFat").value = "";

        const preview = document.getElementById("mealContentsPreview");
        if (preview) preview.style.display = "none";
    }

    const autofillMealBtn = document.getElementById("autofillMealBtn");
    if (autofillMealBtn) {
        autofillMealBtn.addEventListener("click", async () => {
            const statusEl = document.getElementById("autofillStatus");
            const description = (document.getElementById("manualMealDescription")?.value || "").trim();

            if (!description) {
                alert("Please describe your meal first.");
                return;
            }

            if (statusEl) statusEl.innerText = "Estimating with Ollama...";

            try {
                const data = await apiJson(`${API_BASE}/meal_autofill`, {
                    method: "POST",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify({ description }),
                });

                document.getElementById("manualFoodName").value = data.meal_name || "";
                document.getElementById("manualServings").value = data.servings || 1;
                document.getElementById("manualCalories").value = data.calories || 0;
                document.getElementById("manualProtein").value = data.protein || 0;
                document.getElementById("manualCarbs").value = data.carbs || 0;
                document.getElementById("manualFat").value = data.fat || 0;

                const preview = document.getElementById("mealContentsPreview");
                if (preview) {
                    document.getElementById("previewMealName").innerText = data.meal_name || "-";
                    document.getElementById("previewServings").innerText = data.servings || 0;
                    document.getElementById("previewCalories").innerText = data.calories || 0;
                    document.getElementById("previewProtein").innerText = data.protein || 0;
                    document.getElementById("previewCarbs").innerText = data.carbs || 0;
                    document.getElementById("previewFat").innerText = data.fat || 0;
                    preview.style.display = "block";
                }

                if (statusEl) {
                    const confidence = Math.round(Number(data.confidence || 0) * 100);
                    statusEl.innerText = `Filled by Ollama (${confidence}% confidence). Review before saving.`;
                }
            } catch (err) {
                console.error("Meal autofill failed", err);
                if (statusEl) statusEl.innerText = "Autofill failed. Please enter values manually.";
                alert("Could not autofill from Ollama. Please check local model/server.");
            }
        });
    }

    if (manualLogMealBtn) {
        manualLogMealBtn.addEventListener("click", async () => {
            try {
                await logManualMeal();
            } catch (err) {
                console.error("Manual meal logging failed", err);
                alert("Could not add manual meal. Please check backend.");
            }
        });
    }

    if (logPreviewMealBtn) {
        logPreviewMealBtn.addEventListener("click", async () => {
            try {
                await logManualMeal();
            } catch (err) {
                console.error("Preview meal logging failed", err);
                alert("Could not log displayed meal. Please check backend.");
            }
        });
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

        // Call Flask Backend Chat endpoint
        fetch(`${API_BASE}/chat`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ message: text, context: scannedBarcode ? `Product: ${scannedBarcode}` : "" })
        })
        .then(res => res.json())
        .then(data => {
            if (data.response) addChatMessage(data.response, "bot");
            else addChatMessage("Sorry, I could not process that request. " + (data.error || ""), "bot");
        })
        .catch(err => {
            // Default demo response
            setTimeout(() => {
                addChatMessage("**Nutrition Tip!** Make sure your backend API is running on localhost:5000.", "bot");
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

    // Smooth scrolling & Tab routing
    document.querySelectorAll('.nav-links a').forEach(anchor => {
        anchor.addEventListener('click', function (e) {
            const href = this.getAttribute('href');
            // If it's the "#" home link, just smoothly route to top
            if (href === '#') {
                e.preventDefault();
                window.scrollTo({ top: 0, behavior: 'smooth' });
                return;
            }
            if (href && href.startsWith('#')) {
                e.preventDefault();
                const targetId = href.substring(1);
                const targetEl = document.getElementById(targetId);

                if (targetEl) {
                    // Check if it's a dashboard tab (glass-panel)
                    if (targetEl.classList.contains('glass-panel')) {
                        // Hide all glass panels in dashboard
                        document.querySelectorAll('#dashboard-view .glass-panel').forEach(panel => {
                            panel.style.display = 'none';
                            panel.classList.remove('active', 'slide-up-anim');  
                        });
                        // Show the selected one
                        targetEl.style.display = 'block';
                        targetEl.classList.add('active', 'slide-up-anim');      
                    } else {
                        // Regular smooth scroll for landing page
                        targetEl.scrollIntoView({ behavior: 'smooth' });        
                    }
                }
            }
        });
    });
});
