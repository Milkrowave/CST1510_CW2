import streamlit as st
import plotly.express as px
from plotly.colors import named_colorscales
from app_model.db import ConnectDatabase
from app_model.records import GetAllRecords
from app_model.session import RequiredLogin

st.set_page_config(page_title="Dashboard", layout="wide")
RequiredLogin()

st.title("Dashboard")
conn = ConnectDatabase()
df = GetAllRecords(conn)
conn.close()

if df.empty:
    st.info("The database is empty. Run `python load_data.py` in the terminal first.")
    st.stop()

# choose what to look at
text_columns = list(df.select_dtypes(exclude="number").drop(columns="flag").columns)
number_columns = [c for c in df.select_dtypes("number").columns if c != "row_id"]

category = st.sidebar.selectbox("Group by (text column)", text_columns)
value = st.sidebar.selectbox("Measure (number column)", number_columns)
MapColour = st.sidebar.selectbox("Map colour", named_colorscales())
# filter
choices = sorted(df[category].dropna().unique())
chosen = st.sidebar.multiselect(f"Show these {category} values", choices, default=choices)
df = df[df[category].isin(chosen)].dropna(subset=[value])

if df.empty:
    st.warning("No rows match these filters.")
    st.stop()

# headline numbers
c1, c2, c3 = st.columns(3)
c1.metric("Rows", len(df))
c2.metric(f"Average {value}", round(df[value].mean(), 2))
c3.metric(f"Highest {value}", df[value].max())

# charts
left, right = st.columns(2)
left.subheader(f"Rows per {category}")
left.bar_chart(df[category].value_counts())
right.subheader(f"Average {value} per {category}")
right.bar_chart(df.groupby(category)[value].mean())

st.subheader(f"Every row: {value}")
st.line_chart(df[value].reset_index(drop=True))

# world map 
WorldMap = px.choropleth(
                        df,
                        locations = "country",  
                        color = value, 
                        locationmode="country names", 
                        title = "WORLD MAP",
                        hover_name = "country",  
                        hover_data = {"country":False},
                        color_continuous_scale = MapColour)


st.plotly_chart(WorldMap, use_container_width = True)

PieChart = px.pie(df.groupby("continent")[value].sum().reset_index(),
                  title=f"{value} by continent",
                  hover_name="continent",
                  values=value,
                  hover_data=value)

st.plotly_chart(PieChart, use_container_width = True)                  