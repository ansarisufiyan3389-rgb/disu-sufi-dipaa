# 🍱 Smart Canteen – Budget Based Food Recommendation System

> **A smart, budget-optimized food recommendation and ordering web application for school and college canteens.**

---

## 🌟 Key Features

1. **💡 AI Budget Recommendation Engine**:
   - **Exact Budget Challenge**: Finds combinations that hit the exact budget entered (e.g. ₹100 = Burger ₹50 + Momos ₹40 + Chai ₹10 = ₹100 🎯).
   - **Closest Fit & Savings Calculator**: If exact is not possible, suggests the highest value combo under budget and highlights money saved.
   - **Multi-Preference Filtering**: *Spicy*, *Filling / Heavy*, *Healthy*, *Light Bites*, *Sweet*, *Beverages / Chai*.
   - **Person Count Multiplier**: Automatically calculates portions for 1, 2, 3+ students.
   - **Curated Combos**: *Exact Match*, *Most Filling (High Calorie)*, *Best Value*, *Snack Attack*.

2. **🛒 Customer Ordering & Payment Simulation**:
   - Dynamic interactive food tray & checkout.
   - **UPI QR Code Simulation**: Dynamic QR code for Google Pay / PhonePe / Paytm.
   - **Cash & Campus Smart Card** modes.
   - **Kitchen Token Receipt**: Generates printable receipt with unique order token (e.g. `#CAN-8492`).

3. **🔔 Live Kitchen Order Tracker**:
   - Real-time order progress timeline (*Received* ➔ *Preparing* ➔ *Ready to Collect* ➔ *Completed*).

4. **👨‍🍳 Canteen Admin & Manager Dashboard**:
   - Live real-time incoming order stream with status action buttons.
   - Menu inventory CRUD (Add, Edit, Delete food items, adjust prices, calories, category).
   - Instant **In-Stock / Out-of-Stock** toggle switch (automatically syncs with the recommendation engine).
   - Daily sales & revenue analytics + top 5 bestselling food items.

5. **📖 Academic Viva & Documentation Guide**:
   - Built-in `/docs` page detailing problem statement, Knapsack algorithm analysis, DB schema, and Viva Voce Q&A.

---

## 🏗️ Tech Stack

- **Backend**: Python 3.14 + Flask (RESTful API architecture)
- **Database**: SQLite3 (`canteen.db`)
- **Frontend**: Semantic HTML5, Modern CSS3 (Glassmorphism & Responsive Flexbox/Grid), Vanilla JavaScript (ES6+ async/fetch)

---

## 🚀 How to Run the Project

### 1. Prerequisites
- Python 3.8+ installed on your system.

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Run the Application
```bash
python app.py
```

### 4. Open in Browser
Visit: **[http://127.0.0.1:5000](http://127.0.0.1:5000)**

---

## 📂 Project Structure

```
digital canteeen/
├── app.py                     # Main Flask Application & REST API Endpoints
├── database.py                # SQLite database setup & seed menu items
├── recommendation.py          # Knapsack & Backtracking combination algorithm
├── requirements.txt           # Python dependencies (Flask, Werkzeug)
├── canteen.db                 # SQLite database file (auto-generated)
├── static/
│   ├── css/
│   │   ├── style.css          # Main responsive & glassmorphism stylesheet
│   │   └── admin.css          # Admin panel & dashboard styles
│   └── js/
│       ├── app.js             # Recommender UI, slider & cart state
│       ├── checkout.js        # Checkout, UPI QR simulation & receipt modal
│       └── admin.js           # Admin live order updater & stock toggles
├── templates/
│   ├── base.html              # Base navigation & layout template
│   ├── index.html             # Customer Recommendation Engine home page
│   ├── menu.html              # Full Canteen Food Catalog with search
│   ├── checkout.html          # Order Review, Payment Simulation & Receipt
│   ├── track.html             # Live Kitchen Order Status tracker
│   ├── admin.html             # Canteen Manager & Kitchen Admin Dashboard
│   └── docs.html              # College Viva Documentation & Architecture
└── README.md                  # Project documentation & viva guide
```

---

## 🧮 Recommendation Algorithm Details

The engine models food selection as a **Bounded Multi-Choice Knapsack / Subset Sum Problem**.

### Scoring Formula:
$$\text{Score} = \left(\frac{\text{Total Price}}{\text{Budget}} \times 45\right) + \left(\frac{\text{Matching Items}}{\text{Total Items}} \times 30\right) + \text{Portion Bonus} + \text{Variety Bonus}$$

- If $\text{Total Price} == \text{Budget}$, a **10-point Exact Match bonus** is awarded.
- Items marked `is_available = 0` or `stock = 0` are excluded in the database query layer before combinations are computed.
