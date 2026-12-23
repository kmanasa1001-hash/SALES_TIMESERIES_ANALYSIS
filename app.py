import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from statsmodels.tsa.seasonal import seasonal_decompose
from statsmodels.tsa.holtwinters import ExponentialSmoothing

st.set_page_config(page_title="Time Series Analysis", page_icon="📈", layout="wide")

st.title("📈 Time Series Analysis Dashboard")
st.caption("Explore trends, seasonality, moving averages, and future forecasts.")

@st.cache_data
def load_sample():
    return pd.read_csv("data/sample_sales.csv")

with st.sidebar:
    st.header("Data")
    uploaded = st.file_uploader("Upload a CSV file", type=["csv"])
    st.info("Your CSV needs a date column and a numeric value column.")

try:
    raw = pd.read_csv(uploaded) if uploaded else load_sample()
except Exception as e:
    st.error(f"Could not read the CSV: {e}")
    st.stop()

st.subheader("1. Select columns")
cols = list(raw.columns)
if len(cols) < 2:
    st.error("The CSV must contain at least two columns: one date column and one numeric value column.")
    st.stop()

c1, c2 = st.columns(2)
with c1:
    date_col = st.selectbox("Date column", cols, index=0)
with c2:
    numeric_cols = [c for c in cols if c != date_col and pd.api.types.is_numeric_dtype(raw[c])]
    value_col = st.selectbox("Value column", numeric_cols or [c for c in cols if c != date_col])

df = raw[[date_col, value_col]].copy()
df.columns = ["Date", "Value"]
df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
df["Value"] = pd.to_numeric(df["Value"], errors="coerce")
df = df.dropna().sort_values("Date")
df = df.groupby("Date", as_index=False)["Value"].sum()

if len(df) < 3:
    st.error("Please provide at least 3 valid date/value rows.")
    st.stop()

st.subheader("2. Overview")
min_date, max_date = df["Date"].min().date(), df["Date"].max().date()
start, end = st.date_input("Choose date range", value=(min_date, max_date), min_value=min_date, max_value=max_date)
if isinstance(start, tuple):
    start, end = start
filtered = df[(df["Date"].dt.date >= start) & (df["Date"].dt.date <= end)].copy()
if len(filtered) < 2:
    st.warning("Choose a date range containing at least two records.")
    st.stop()

total = filtered["Value"].sum()
average = filtered["Value"].mean()
highest = filtered["Value"].max()
lowest = filtered["Value"].min()
m1, m2, m3, m4 = st.columns(4)
m1.metric("Total", f"{total:,.2f}")
m2.metric("Average", f"{average:,.2f}")
m3.metric("Maximum", f"{highest:,.2f}")
m4.metric("Minimum", f"{lowest:,.2f}")

st.subheader("3. Time trend")
freq = st.selectbox("Resample frequency", ["Daily", "Weekly", "Monthly", "Quarterly", "Yearly"], index=2)
freq_map = {"Daily": "D", "Weekly": "W", "Monthly": "ME", "Quarterly": "QE", "Yearly": "YE"}
series = filtered.set_index("Date")["Value"].resample(freq_map[freq]).sum().dropna()
trend = series.rename("Value").reset_index()
fig = px.line(trend, x="Date", y="Value", markers=True, title=f"{freq} values over time")
st.plotly_chart(fig, use_container_width=True)

st.subheader("4. Moving average")
window = st.slider("Moving average window (periods)", min_value=2, max_value=max(2, min(24, len(series))), value=min(3, max(2, len(series))))
ma = pd.DataFrame({"Date": series.index, "Actual": series.values})
ma["Moving average"] = series.rolling(window=window).mean().values
fig_ma = go.Figure()
fig_ma.add_trace(go.Scatter(x=ma["Date"], y=ma["Actual"], mode="lines+markers", name="Actual"))
fig_ma.add_trace(go.Scatter(x=ma["Date"], y=ma["Moving average"], mode="lines", name=f"{window}-period moving average"))
fig_ma.update_layout(title="Actual values vs moving average", xaxis_title="Date", yaxis_title="Value")
st.plotly_chart(fig_ma, use_container_width=True)

st.subheader("5. Seasonal decomposition")
st.write("Decomposition separates a series into trend, seasonal, and residual components.")
period = st.number_input("Seasonal period (e.g. 12 for monthly data)", min_value=2, max_value=max(2, len(series)//2), value=min(12, max(2, len(series)//2)))
if st.button("Run seasonal decomposition"):
    if len(series) < 2 * int(period):
        st.warning(f"At least {2 * int(period)} resampled observations are recommended for this period.")
    else:
        try:
            result = seasonal_decompose(series, model="additive", period=int(period), extrapolate_trend="freq")
            components = pd.DataFrame({
                "Observed": result.observed,
                "Trend": result.trend,
                "Seasonal": result.seasonal,
                "Residual": result.resid
            })
            st.line_chart(components, use_container_width=True)
        except Exception as e:
            st.error(f"Decomposition could not be calculated: {e}")

st.subheader("6. Forecast future values")
st.write("Forecast uses Holt-Winters exponential smoothing. It is a baseline forecast, not a guarantee.")
steps = st.slider("Number of future periods", 1, 24, 6)
if st.button("Generate forecast"):
    if len(series) < 6:
        st.warning("At least 6 time periods are recommended for forecasting.")
    else:
        try:
            model = ExponentialSmoothing(series, trend="add", seasonal=None, initialization_method="estimated")
            fitted = model.fit()
            forecast = fitted.forecast(steps)
            hist = pd.DataFrame({"Date": series.index, "Value": series.values, "Type": "Historical"})
            future = pd.DataFrame({"Date": forecast.index, "Value": forecast.values, "Type": "Forecast"})
            combined = pd.concat([hist, future], ignore_index=True)
            fig_fc = px.line(combined, x="Date", y="Value", color="Type", markers=True, title="Historical data and forecast")
            st.plotly_chart(fig_fc, use_container_width=True)
            st.dataframe(future, use_container_width=True)
            st.download_button("Download forecast CSV", future.to_csv(index=False), "forecast.csv", "text/csv")
        except Exception as e:
            st.error(f"Forecast failed: {e}")

st.subheader("7. Data preview and download")
st.dataframe(filtered, use_container_width=True)
st.download_button("Download filtered data", filtered.to_csv(index=False), "filtered_time_series.csv", "text/csv")

st.caption("Tip: use regularly spaced observations for more reliable time-series analysis.")
