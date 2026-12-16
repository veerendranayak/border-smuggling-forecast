# Interactive Participant Exercise: Basics of AI & Machine Learning (Kahoot!)

## How to Launch Live on Kahoot! (Takes ~2 Minutes)
1. Go to **https://create.kahoot.it** and sign in (free account works).
2. Click **Create → Kahoot → Blank canvas**.
3. Click **Add question → Import spreadsheet** and upload **`kahoot_ai_ml_basics_quiz.xlsx`**.
4. Click **Save → Host live**, and share the **Game PIN** with participants to join at **https://kahoot.it** from their phones or laptops.

---

## Quiz Questions, Correct Answers & Facilitator Talking Points

### Q1. What is the main difference between AI and Machine Learning? *(20s)*
- **1.** AI is the broad field; ML learns patterns from data ✅
- **2.** ML is older and broader than Artificial Intelligence
- **3.** AI only uses Excel; ML only uses robotics
- **4.** There is no difference; they are identical
- **Takeaway:** AI is the umbrella concept of smart machines; ML is a subset where systems learn patterns directly from historical data.

### Q2. In our border project, what are FICN, Arms, Drugs, and Month? *(20s)*
- **1.** Hardware components
- **2.** Features (inputs & tracked variables) ✅
- **3.** Hyperlinks
- **4.** Database passwords
- **Takeaway:** Features are the measurable attributes or variables (like event flags, check post, month) used by an ML model.

### Q3. Learning from past data that already has known answers is called? *(20s)*
- **1.** Unsupervised Learning
- **2.** Random Guessing
- **3.** Supervised Learning ✅
- **4.** Manual Coding
- **Takeaway:** Supervised learning trains on historical examples where the outcome (e.g., past smuggling counts or risk labels) is known.

### Q4. Why do we assign higher weights to Arms (10) than Contraband (4)? *(20s)*
- **1.** Because Arms is alphabetically first
- **2.** Because Contraband is never smuggled
- **3.** To make the Excel file smaller
- **4.** To reflect higher security severity in the risk score ✅
- **Takeaway:** Weights let domain experts encode operational priority so high-threat items carry greater impact in the Risk Score.

### Q5. Predicting exact incident counts (e.g., 28 cases) is what ML task? *(20s)*
- **1.** Clustering
- **2.** Regression ✅
- **3.** Image Filtering
- **4.** Text Translation
- **Takeaway:** Regression predicts continuous numerical values (like monthly incident counts), whereas Classification predicts categories.

### Q6. Assigning a month to Low, Medium, High, or Critical risk is called? *(20s)*
- **1.** Classification (Labeling) ✅
- **2.** Encryption
- **3.** Data Compression
- **4.** Web Scraping
- **Takeaway:** Grouping records into discrete categories or labels (Low/Medium/High/Critical) is a classification/labeling task.

### Q7. Why did our AI predict a Drugs spike in March 2027? *(20s)*
- **1.** The AI guessed a random month
- **2.** March has the most letters in its name
- **3.** Historical 2024–2026 data showed Drugs surge during Holi ✅
- **4.** Because check posts close in March
- **Takeaway:** ML models detect recurring seasonal & event correlations from historical training data and project them onto future calendars.

### Q8. What happens if an ML model memorizes past data instead of patterns? *(30s)*
- **1.** Super-intelligence
- **2.** Faster internet speed
- **3.** Automatic data cleaning
- **4.** Overfitting (poor accuracy on new future data) ✅
- **Takeaway:** Overfitting occurs when a model memorizes noise in training data and fails to generalize to unseen future months.

### Q9. Why do we use Cross-Validation before trusting a 2027 forecast? *(30s)*
- **1.** To delete 50% of the Excel rows
- **2.** To test model accuracy on unseen slices of past data ✅
- **3.** To change the font color of charts
- **4.** To skip training the model
- **Takeaway:** Cross-validation holds out parts of historical data to measure realistic prediction error (MAE / R²) before forecasting.

### Q10. What is the best role for AI in border force deployment? *(20s)*
- **1.** Replacing all human officers completely
- **2.** Working without any historical data
- **3.** Decision-support tool assisting human commanders ✅
- **4.** Making secret unexplainable guesses
- **Takeaway:** Effective AI augments human judgment with data-backed forecasts and explainable drivers, leaving final command to officers.
