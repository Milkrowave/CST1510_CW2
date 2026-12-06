import streamlit as st

from app_model.db import ConnectDatabase
from app_model.records import CountRecords, GetAllRecords, GetColumns, SearchRecords
from app_model.session import RequiredLogin
st.set_page_config(page_title="Data", layout="wide", page_icon=":chart_with_upwards_trend:")
RequiredLogin()

st.title("Covid-19 related data")
conn = ConnectDatabase()

try:
    df = GetAllRecords(conn)
except Exception:          # the records table does not exist yet
    st.info("The database has no data yet. Run `python load_data.py` in the terminal first.")
    st.stop()

# search
left, right = st.columns([1, 2])
search_column = left.selectbox("Search in column", GetColumns(conn))
search_text = right.text_input("Contains")
if search_text:
    df = SearchRecords(conn, search_column, search_text)

# sort
sort_column = st.selectbox("Sort by", df.columns)
largest_first = st.checkbox("Largest first", value=True)
df = df.sort_values(sort_column, ascending=not largest_first)

st.caption(f"Showing {len(df)} of {CountRecords(conn)} rows")
st.dataframe(df, column_config={"flag": st.column_config.ImageColumn()}, hide_index=True)
conn.close()


