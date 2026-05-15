import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import requests
from io import StringIO
from datetime import datetime

st.title("COVID-19 Dashboard")
st.write("Data from Johns Hopkins University")

#reading in the data
url = "https://raw.githubusercontent.com/CSSEGISandData/COVID-19/master/csse_covid_19_data/csse_covid_19_time_series/time_series_covid19_confirmed_global.csv"

response = requests.get(url)
df = pd.read_csv(StringIO(response.text))

#st.write(df)
#from this structure I see that its in wide format and many countries are missing province/state

countries = sorted(df["Country/Region"].unique())
#these are the unique countries in the dataset, sorted alphabetically

#give people the option to select multiple countries to compare
st.sidebar.header("Options")
selected_countries = st.sidebar.multiselect(
    "Select countries",
    countries,
    default=["Brazil"]
)
#im using Brazil as a default country to show the data, but users can select multiple countries to compare

#the idea is to give users a choice between the daily or the cumulative cases, and then show the line chart for the selected countries

view_mode = st.sidebar.radio("Display", ["Cumulative", "Daily"])


# CHUNKING BY COUNTRY AND DAILY OR CUMULATIVE CALCULATION #
#to get the daily count, we can group by country and sum the cases for each country, 
#then take the difference between consecutive days to get the daily count
#for the selected country (i looked at china as example), we have multiple rows for each province/state, we need to aggregate them to get the total cases for the country

fig = go.Figure()

for country in selected_countries:
    # can filter the df by country, drop the unnecessary columns, and sum the cases for each date to get the total cases for the country
    country_df = df[df["Country/Region"] == country]
    country_df = country_df.drop(columns=["Province/State", "Country/Region", "Lat", "Long"])
    country_df = country_df.sum()

    #reshape into Date and Cases columns --> 
    country_df = country_df.reset_index()
    country_df.columns = ["Date", "Cases"]
    country_df["Date"] = pd.to_datetime(country_df["Date"])

    #to get the daily count, we can take the difference between consecutive days to get the daily count
    if view_mode == "Daily":
        country_df["Cases"] = country_df["Cases"].diff()

    fig.add_trace(go.Scatter(
        x=country_df["Date"],
        y=country_df["Cases"],
        mode="lines",
        name=country
    ))

#the line chart was kinda ugly with the streamlit line_chart function, so I used plotly to create a more customizable line chart
fig.update_layout(
    title="COVID-19 Cases Over Time",
    xaxis_title="Date",
    yaxis_title="Number of Cases",
    xaxis=dict(
        tickformat="%b %Y",
        tickangle=90
    ),
    legend_title="Country",
    template="plotly_dark"
)

st.plotly_chart(fig, use_container_width=True)