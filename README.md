# Zippto Night Owl 🌙

### Are Late-Night Orders Making or Losing Money?

**AccioJob India AI Open – Round 2 | Data Analyst Challenge**

## 1. Project Overview

Zippto Night Owl is a data analytics project that investigates whether late-night food delivery operations are profitable.

The project analyzes order data, delivery costs, store operating costs, customer behaviour, refunds, and a free-delivery experiment to understand late-night business performance.

**Analysis Period:** 28 September – 22 November 2026  
**Night Definition:** 12:00 AM – 4:00 AM IST

## 2. Business Problem

Zippto operates late-night delivery services across four Indian cities. However, late-night operations involve additional rider and store costs.

The main objective is to identify:

- Whether late-night orders generate positive contribution.
- Which cities and hours are more profitable.
- How customer behaviour differs between day and night.
- Whether free delivery improves customer conversion.
- What actions can improve late-night profitability.

## 3. Key Findings

| Metric                   |     Result |
| ------------------------ | ---------: |
| Total analyzed orders    |    173,726 |
| Night orders             |     29,343 |
| Night order share        |     16.89% |
| Day contribution/order   |     ₹97.17 |
| Night contribution/order |    -₹21.52 |
| Total night contribution | -₹6,31,513 |

### City-wise Night Profitability

| City      | Contribution per Order |
| --------- | ---------------------: |
| Bengaluru |                 -₹1.77 |
| Mumbai    |                 -₹9.41 |
| Gurugram  |                -₹50.65 |
| Hyderabad |                -₹52.14 |

**Key Insight:** Current late-night operations are loss-making after allocating night store operating costs.

### Free Delivery Experiment

The experiment compared customers assigned to free delivery against a control group.

- Free delivery increased night orders per assigned customer by approximately 14.85%.
- Conversion improvement was not statistically significant.
- Contribution per assigned customer was lower in the free-delivery group.

**Recommendation:** Avoid scaling blanket free delivery without further profitability testing.

## 4. Tools & Technologies

- Python
- Pandas
- NumPy
- Jupyter Notebook
- Streamlit
- Plotly
- Statistical Analysis
- Git & GitHub

## 5. Dashboard Features

The interactive Streamlit dashboard includes:

- KPI cards for orders, revenue and contribution.
- City-wise night profitability.
- Hour-wise performance.
- Day vs Night comparison.
- Weekly contribution trends.
- Free-delivery experiment analysis.
- City, period, hour, week and experiment filters.
- Order ID drill-down search.

## 6. Data Cleaning & Analysis

The project includes:

- Duplicate order removal.
- Test order exclusion.
- City name standardization.
- UTC to IST timestamp conversion.
- Refund identification and matching.
- Rider and store cost allocation.
- Revenue and contribution calculations.
- Customer-level experiment analysis.

## 7. Project Structure

```text
Zippto_Night_Owl_Analysis/
│
├── data/
│   ├── orders.csv
│   ├── customers.csv
│   ├── stores.csv
│   ├── riders.csv
│   ├── experiment_assignment.csv
│   ├── cost_sheet.json
│   ├── cost_rider_by_hour.csv
│   └── questions.md
│
├── dashboard/
│   ├── app.py
│   ├── requirements.txt
│   └── data/
│       ├── analysis_orders.csv
│       ├── experiment_assignment.csv
│       ├── rider_cost.csv
│       └── stores.csv
│
├── reports/
│   ├── Zippto_CFO_Recommendation_Memo.docx
│   └── Zippto_AI_Usage_Reflection.docx
│
├── 01_Zippto_Night_Owl_Analysis.ipynb
├── README.md
├── requirements.txt
├── night_refunds_by_city.csv
└── night_refunds_by_hour.csv
```

## 8. How to Run the Dashboard

1. Clone or download this repository.
2. Open the project folder in VS Code.
3. Open the terminal.
4. Navigate to the dashboard folder:

```bash
cd dashboard
```

5. Install the required libraries:

```bash
pip install -r requirements.txt
```

6. Run the Streamlit application:

```bash
python -m streamlit run app.py
```

7. Open the local URL displayed in the terminal.

## 9. Business Recommendations

- Review night operations city by city.
- Prioritize Bengaluru for improvement because it is closest to break-even.
- Investigate high-loss cities, especially Hyderabad and Gurugram.
- Optimize fixed store operating costs.
- Review late-night discounts, refunds and average order value.
- Avoid blanket free-delivery campaigns without measuring contribution.

## 10. Deliverables

- Data cleaning and analysis notebook.
- Interactive Streamlit dashboard.
- CFO Recommendation Memo.
- AI Usage Reflection.

## 11. Conclusion

The analysis shows that late-night demand exists, but demand alone does not guarantee profitability.

Zippto should focus on improving contribution per order, optimizing operating costs and testing targeted city-level strategies before expanding late-night operations.

---

**Project:** Zippto Night Owl  
**Challenge:** AccioJob India AI Open – Round 2  
**Role:** Data Analyst Project
