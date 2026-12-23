# Time Series Analysis Dashboard (Streamlit)

A beginner-friendly project for exploring time-based data. It includes:
- CSV upload
- Date/value column selection
- Summary statistics
- Daily/weekly/monthly/quarterly/yearly aggregation
- Trend visualization
- Moving averages
- Seasonal decomposition
- Holt-Winters baseline forecasting
- CSV downloads

## 1. Requirements
- Python 3.9 or newer
- Internet connection for installing packages

## 2. Run on Windows (CMD)

```cmd
cd path\to\time_series_streamlit_dashboard
python -m venv venv
venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements.txt
streamlit run app.py
```

Streamlit will open the dashboard in your browser. If it does not, visit:
`http://localhost:8501`

## 3. CSV format

Your CSV must contain:
- One date column (example: `Date`)
- One numeric column (example: `Sales`)

Example:

```csv
Date,Sales
2024-01-01,120
2024-02-01,135
2024-03-01,128
```

The included `data/sample_sales.csv` contains 36 months of sample sales data.

## 4. How to use
1. Start the app using `streamlit run app.py`.
2. Use the included sample data or upload your own CSV.
3. Select the date and numeric value columns.
4. Choose a date range and resampling frequency.
5. Explore the trend and moving-average charts.
6. Run seasonal decomposition when enough observations are available.
7. Generate a baseline forecast and download the result.

## 5. Important notes
- This is a learning/demo project. Sample sales data is synthetic, not real business data.
- Seasonal decomposition needs enough observations (at least two full periods is a useful minimum).
- The forecast is a simple statistical baseline and should not be treated as guaranteed future sales.
- For best results, use regularly spaced dates and handle missing dates appropriately.


AUTHOR-KOKKALAKONDA MANASA