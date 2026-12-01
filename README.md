# Online Retail Data Analytics & Customer Segmentation

## 🚀 Live Interactive Dashboard

Explore the deployed Streamlit application:

[👉 View Live Dashboard](https://online-retail-data-analytics.streamlit.app/)

## Project Overview
This project focuses on analyzing an online retail dataset to understand sales performance, customer purchasing behavior, product performance, and customer segmentation.

The project uses Python for data cleaning, exploratory data analysis (EDA), RFM analysis, and an interactive dashboard built with Streamlit.

## Objectives
- Clean and preprocess retail transaction data.
- Analyze sales and revenue trends.
- Identify top-performing products and countries.
- Understand customer purchasing behavior.
- Segment customers using RFM (Recency, Frequency, Monetary) analysis.
- Present insights through an interactive dashboard.

## Tools & Technologies
- Python
- Pandas
- NumPy
- Matplotlib
- Plotly
- Streamlit
- Jupyter Notebook
- Excel

## Project Structure
```text
online-retail-data-analytics/
│
├── screenshots/
├── .gitignore
├── README.md
├── analysis_report.md
├── dashboard.py
├── online_retail.csv.gz
├── requirements.txt
├── retail_data_analysis.ipynb
└── rfm_analysis.ipynb
```

## Key Results
Based on the cleaned transaction data:

- Total Revenue: £8,887,208.89
- Total Customers: 4,338
- Total Orders: 18,532
- Total Products: 3,665
- Countries: 37
- Average Order Value: Approximately £479.56

## RFM Customer Segmentation
RFM analysis was performed using:
- Recency: How recently a customer purchased.
- Frequency: How often a customer purchased.
- Monetary: How much a customer spent.

The analysis identified customer groups such as Champions, Loyal Customers, Potential Loyalists, At Risk, and Lost Customers.

## Interactive Dashboard
The Streamlit dashboard includes:
- Overview
- Sales Trends
- Geography
- Products
- Customer RFM
- Categories

## Dashboard Screenshots

### 1. Overview
![Overview](screenshots/01%20%E2%80%94%20Overview.png)

### 2. Sales Trends
![Sales Trends](screenshots/02%20%E2%80%94%20Sales%20Trends.png)

### 3. Customer RFM
![Customer RFM](screenshots/03%20%E2%80%94%20Customer%20RFM.png)

### 4. Categories
![Categories](screenshots/04%20%E2%80%94%20Categories.png)

## How to Run the Project

1. Clone this repository.
2. Install the required packages:

```bash
pip install -r requirements.txt
```

3. Place the original dataset file `Online Retail.xlsx` in the project folder.
4. Run the dashboard:

```bash
streamlit run dashboard.py
```

## Note
The original Excel dataset and customer-level RFM output are excluded from this public repository.

## Author
Created as a Data Analytics Portfolio Project.
