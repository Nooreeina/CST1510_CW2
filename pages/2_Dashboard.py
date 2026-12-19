"""
pages/2_Dashboard.py - Week 11: numbers and charts about the data.
"""

import altair as alt
import pandas as pd
import streamlit as st

from app_model.db import connect_database
from app_model.records import get_all_records
from app_model.session import require_login

st.set_page_config(page_title="Dashboard", layout="wide")
require_login()

st.title("Dashboard")
conn = connect_database()
df = get_all_records(conn)
conn.close()

if df.empty:
    st.info("The database is empty. Run `python load_data.py` in the terminal first.")
    st.stop()

# choose what to look at
text_columns = list(df.select_dtypes(exclude="number").columns)
number_columns = [c for c in df.select_dtypes("number").columns if c != "row_id"]

#sorted the column list with id
number_columns.sort(key=lambda c: c.lower().endswith("id"))

#stop with a clear message if there is nothing to choose from
if not text_columns or not number_columns:
    st.warning("The data needs at least one text column and one number column.")
    st.stop()



#control fr sidebar for user to choose
category = st.sidebar.selectbox("Group by (text column)", text_columns)
value = st.sidebar.selectbox("Measure (number column)", number_columns)

#limit how many groups the charts show
top_n = st.sidebar.slider("Show top N groups in charts", 5, 50, 15)

#filter
choices = sorted(df[category].dropna().unique())

#no filter at start
chosen = st.sidebar.multiselect(
    f"Only show these {category} values",
    choices,
    placeholder=f"All {category} values",
)
if chosen:
    df = df[df[category].isin(chosen)]
df = df.dropna(subset=[value])

if df.empty:
    st.warning("No rows match these filters.")
    st.stop()

#dashboard header
c1, c2, c3, c4 = st.columns(4) #adding the data in separated columns
c1.metric("Rows", f"{len(df):,}")  #rows left
c2.metric(f"Different {category} values", df[category].nunique()) #number of groups left
c3.metric(f"Average {value}", f"{df[value].mean():,.2f}") #its average
c4.metric(f"Highest {value}", f"{df[value].max():,}") #its maximum

#tabs keep related contents in one
tab_overview, tab_spread, tab_data = st.tabs(["Overview", "Spread", "Data"])

#charts
with tab_overview:
    left, right = st.columns(2)
    left.subheader(f"Rows per {category} (top {top_n})")
    left.bar_chart(df[category].value_counts().head(top_n))
    right.subheader(f"Average {value} per {category} (top {top_n})")
    right.bar_chart(df.groupby(category)[value].mean().sort_values(ascending=False).head(top_n))

    #toggle for pie chart
    show_pie = st.toggle("Show pie chart")

    if show_pie:
        st.subheader(f"Share of rows per {category}")

        #keep the biggest groups
        counts = df[category].value_counts()#sort from biggest to smalles
        pie_counts = counts.head(top_n)

        #too many data so somedata should be merged to display a fair pei than a comlpicated
        if len(counts) > top_n:
            pie_counts = pd.concat([pie_counts, pd.Series({"Other": counts.iloc[top_n:].sum()})])

        #fixed column names ("group", "rows") avoid problems with odd column names
        pie_data = pie_counts.reset_index()
        pie_data.columns = ["group", "rows"]

        pie = alt.Chart(pie_data).mark_arc().encode(
            theta=alt.Theta("rows:Q"),
            color=alt.Color("group:N", title=category),
            tooltip=["group", "rows"],
        )
        st.altair_chart(pie, use_container_width=True)

    #toggle for scatter plot
    show_scatter = st.toggle("Show scatter plot")

    if show_scatter:
        st.subheader("Scatter plot")

        #the scatter plot compares two number columns so we need at least two
        if len(number_columns) < 2:
            st.info("A scatter plot needs at least two number columns. This data only has one.")
        else:
            sc1, sc2, sc3 = st.columns(3)
            x_col = sc1.selectbox("X axis", number_columns, index=0)
            y_col = sc2.selectbox("Y axis", number_columns, index=1)
            colour_by_group = sc3.checkbox(f"Colour by {category}")

            #fixed column names ("x", "y", "group") avoid problems with odd column names
            scatter_data = pd.DataFrame({
                "x": df[x_col].values,
                "y": df[y_col].values,
                "group": df[category].values,
            }).dropna(subset=["x", "y"])

            #only add colour when needed
            colour = (
                alt.Color("group:N", title=category)
                if colour_by_group
                else alt.value("steelblue")
            )

            scatter = alt.Chart(scatter_data).mark_circle(size=60, opacity=0.7).encode(
                x=alt.X("x:Q", title=x_col),
                y=alt.Y("y:Q", title=y_col),
                color=colour,
                tooltip=[
                    alt.Tooltip("group:N", title=category),
                    alt.Tooltip("x:Q", title=x_col),
                    alt.Tooltip("y:Q", title=y_col),
                ],
            ).interactive()
            st.altair_chart(scatter, use_container_width=True)

#histogram shown how the values are spread out
with tab_spread:
    st.subheader(f"How {value} is spread out")
    spread = pd.cut(df[value], bins=20).value_counts().sort_index()
    spread.index = spread.index.astype(str)
    st.bar_chart(spread)


with tab_data:
    st.subheader("Filtered rows")
    st.dataframe(df)
    st.download_button("Download as CSV", df.to_csv(index=False), "filtered_data.csv", "text/csv")