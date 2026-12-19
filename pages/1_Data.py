"""
pages/1_Data.py - Week 11: look at the data, search it and sort it.
"""

import streamlit as st

from app_model.db import connect_database
from app_model.records import count_records, get_all_records, get_columns, search_records
from app_model.session import require_login

st.set_page_config(page_title="Data", layout="wide")
require_login()

st.title("Data")
conn = connect_database()

try:
    df = get_all_records(conn)
except Exception:          # the records table does not exist yet
    st.info("The database has no data yet. Run `python load_data.py` in the terminal first.")
    st.stop()


#search repo name
st.subheader("Search Repositories")#heading

search_name = st.text_input(
    "Search by repository name",
    placeholder="Enter a repository name..."
)

#filter teh record with user entered
if search_name.strip():

    df = df[
        df["name"].astype(str).str.contains(           #search the repo name
            search_name.strip(),
            na=False,
            regex=False
        )
    ]

#no match fr repo name
if df.empty:
    st.warning("No repositories found matching your search.")#when repo name isnt available



#display number of records
st.caption(f"Showing {len(df)} of {count_records(conn)} rows")



#display data
st.dataframe(
    df,
    hide_index=True,
    width="stretch",
    height=550,
    column_config={
        "row_id": st.column_config.NumberColumn(
            "Row",
            width="small"
        ),

        "id": st.column_config.NumberColumn(
            "Repository ID",
            width="medium"
        ),

        "name": st.column_config.TextColumn(
            "Repository Name",
            width="medium"
        ),

        "html_url": st.column_config.LinkColumn(
            "GitHub Link",
            width="medium",
            display_text="Open Repository"
        ),

        "description": st.column_config.TextColumn(
            "Description",
            width="large"
        ),

        "fork": st.column_config.NumberColumn(
            "Fork",
            width="small"
        ),

        "topics": st.column_config.TextColumn(
            "Topics",
            width="medium"
        ),

        "owner_id": st.column_config.NumberColumn(
            "Owner ID",
            width="medium"
        )
    }
)

conn.close()