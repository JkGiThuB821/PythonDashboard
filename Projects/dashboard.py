import streamlit as st
import plotly.express as px
import pandas as pd
import os
from pathlib import Path
import warnings
warnings.filterwarnings("ignore")

st.set_page_config(page_title="Superstore", page_icon=":bar_chart:", layout="wide")

st.title(":bar_chart: Superstore Sales Dashboard")
st.markdown('<style>div.block-container{padding-top:1rem;}</style>', unsafe_allow_html=True)

fl = st.file_uploader("Upload your Superstore sales data CSV file", type=(["csv", "txt", "xlsx", "xls"]))

if fl is not None:
    st.write(fl.name)
    try:
        if fl.name.lower().endswith((".xls", ".xlsx")):
            df = pd.read_excel(fl)
        elif fl.name.lower().endswith((".csv", ".txt")):
            df = pd.read_csv(fl, encoding="ISO-8859-1")
        else:
            st.error("Unsupported file type")
            st.stop()
    except Exception as e:
        st.error(f"Error reading file: {e}")
        st.stop()
else:
    base = Path(__file__).parent
    fallback = base / "superstore_sales.xls"
    if not fallback.exists():
        st.error(f"Fallback file not found: {fallback}")
        st.stop()
    try:
        df = pd.read_excel(fallback)
    except Exception as e:
        st.error(f"Error reading fallback file: {e}")
        st.stop()

col1, col2 = st.columns((2))

df["Order Date"] = pd.to_datetime(df["Order Date"])

startDate = df["Order Date"].min()
endDate = df["Order Date"].max()

with col1:
    date1 = pd.to_datetime(st.date_input("Start Date", startDate))

with col2:
    date2 = pd.to_datetime(st.date_input("End Date", endDate))

#copy creates a new DataFrame to avoid SettingWithCopyWarning
df = df[(df["Order Date"] >= date1) & (df["Order Date"] <= date2)].copy()


st.sidebar.header("Choose your filter: ")
region = st.sidebar.multiselect(
    "Select the Region:", df["Region"].unique())
if not region:
    df2 = df.copy()
else:
    df2 = df[df["Region"].isin(region)].copy()


#create for state

state = st.sidebar.multiselect(
    "Select the State:", df2["State"].unique())

if not state:
    df3 = df2.copy()
else:
    df3 = df2[df2["State"].isin(state)].copy()

#create for city 
city = st.sidebar.multiselect(
    "Select the City:", df3["City"].unique())

# Simplified filtering logic
filtered_df = df.copy()

if region:
    filtered_df = filtered_df[filtered_df["Region"].isin(region)]
if state:
    filtered_df = filtered_df[filtered_df["State"].isin(state)]
if city:
    filtered_df = filtered_df[filtered_df["City"].isin(city)]

category_df = filtered_df.groupby(by = ["Category"], as_index = False)["Sales"].sum()

with col1:
    st.subheader("Sales by Category")
    fig = px.bar(category_df, x="Category", y="Sales", text= ["${:,.2f}".format(x) for x in category_df["Sales"]], template="plotly_white")
    st.plotly_chart(fig, use_container_width=True, height = 200)

with col2:
    st.subheader("Region-wise Sales")
    fig = px.pie(filtered_df, names='Region', values='Sales', hole=0.5, template="plotly_white")
    fig.update_traces(text = filtered_df['Region'], textposition='outside')
    st.plotly_chart(fig, use_container_width=True)

#create two columns for metrics and assign to cl1 and cl2
cl1, cl2 = st.columns((2))

with cl1:
    with st.expander("Category_ViewData"):
        st.write(category_df.style.background_gradient(cmap='Blues'))
        csv = category_df.to_csv(index=False).encode('utf-8')
        st.download_button("Download CSV", data=csv, file_name='Category.csv', mime='text/csv', help="Download the filtered data as a CSV file")

with cl2:
    with st.expander("Region_ViewData"):
        region = filtered_df.groupby(by = ["Region"], as_index = False)["Sales"].sum()
        st.write(region.style.background_gradient(cmap='Oranges'))
        csv = category_df.to_csv(index=False).encode('utf-8')
        st.download_button("Download CSV", data=csv, file_name='Region.csv', mime='text/csv', help="Download the filtered data as a CSV file")

filtered_df["month_year"] = filtered_df["Order Date"].dt.to_period("M")
st.subheader("Time series Analysis")

linechart = pd.DataFrame(filtered_df.groupby(filtered_df["month_year"].dt.strftime("%Y: %b"))["Sales"].sum()).reset_index()
fig2 = px.line(linechart, x="month_year", y="Sales", labels = {"Sales": "Amount"}, height=500, width = 1000, template="gridon")

st.plotly_chart(fig2, use_container_width=True)

with st.expander("TimeSeries_ViewData"):
    st.write(linechart.T.style.background_gradient(cmap='Greens'))
    csv = linechart.to_csv(index=False).encode('utf-8')
    st.download_button("Download CSV", data=csv, file_name='TimeSeries.csv', mime='text/csv', help="Download the filtered data as a CSV file")