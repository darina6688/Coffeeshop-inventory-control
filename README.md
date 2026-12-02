[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://coffeeshop-inventory-control.streamlit.app/)
![Python](https://img.shields.io/badge/Python-3.11-blue)
![License](https://img.shields.io/badge/License-MIT-green)

## ☕ Coffee Stock Manager

An interactive web application for coffee shop inventory management with automated alerts and consumption analytics.

**Live Demo:** [https://coffeeshop-inventory-control.streamlit.app/](https://coffeeshop-inventory-control.streamlit.app/)

---

### 🎯 Business Problem

In a coffee shop, staff spends significant time manually checking inventory levels. Critical items (coffee beans, milk, cups) often run out unexpectedly because:
- There's no centralized system to track stock levels
- Orders are placed reactively, not proactively
- No visibility into consumption trends

**Result:** Lost sales, operational disruptions, and wasted time on manual inventory checks.

---

### 💡 Solution

A lightweight web application that:
- Tracks inventory levels for all products and supplies
- Sends automatic alerts when stock reaches reorder thresholds
- Visualizes consumption trends for high-frequency items (milk, coffee)
- Forecasts how many days current stock will last based on recent consumption

**Key design principle:** Visualizations should help make decisions, not just look pretty.

---

### ✨ Features

#### 📊 Dashboard
- **KPI metrics:** Total items, out-of-stock, critical, reorder needed
- **Out-of-stock alerts:** Prominent red block showing items that need immediate attention
- **Color-coded status system:**
  - 🔴 Critical — stock below minimum threshold
  - 🟡 Reorder needed — stock at threshold level
  - 🟢 OK — sufficient stock
- **Consumption chart:** 7/14/30/60-day trends for milk and coffee (most frequently ordered items), showing both consumption and deliveries
- **Days remaining forecast:** How long current stock will last at current consumption rate

#### 📦 Inventory View
- Filterable table by category (Products / Supplies)
- Option to show only items requiring attention

#### ➕ Transactions
- Tabbed interface for recording deliveries and consumption
- Real-time stock updates with immediate threshold warnings
- Full transaction history with timestamps and comments

#### ⚙️ Settings
- Add, edit, or remove items
- Configure minimum thresholds per item
- Flexible units (kg, liters, pieces, packs)
- Reset to demo data for testing

---

### 🛠 Tech Stack

| Component | Technology |
|-----------|-----------|
| Frontend & Backend | Python, Streamlit |
| Data Processing | Pandas |
| Visualization | Plotly (graph_objects) |
| Database | SQLite |
| Deployment | Streamlit Community Cloud |

---

### 🚀 How to Run Locally

```bash
# Clone the repository
git clone https://github.com/darina6688/coffeeshop-inventory-control.git
cd coffeeshop-inventory-control

# Install dependencies
pip install -r requirements.txt

# Run the app
streamlit run app.py
```

The app will open at http://localhost:8501.

---

### Author  
**Darina Gazizova**  
Data Analyst with 5+ years of experience in scientific, logistics, client, and commercial analytics.  
📧 darina.geo88@gmail.com  
💬 Telegram: _@darina_geo_  

**📄 License**    

MIT License  

---
**Screenshots** 

<img width="900" height="2000" alt="dash" src="https://github.com/user-attachments/assets/09187f72-84f3-4e7c-9eef-95e6fbe62504" />
<img width="900" height="800" alt="inventory" src="https://github.com/user-attachments/assets/56125cb3-97ae-4351-b6b0-9fd293166fc7" />
<img width="900" height="1200" alt="transaction" src="https://github.com/user-attachments/assets/62f33467-26bd-45e1-a87c-0fb15582ad19" />
<img width="900" height="700" alt="settings" src="https://github.com/user-attachments/assets/0c7bab64-213c-4d7d-a1f9-330e4678ce2a" />  

---
