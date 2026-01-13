import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import base64
import yfinance as yf
import urllib

st.title("S&P 500 App")
st.markdown("""This app retrieves the S&P 500 Table from wikipedia and corresponding stock price in yahoo finnace""")
st.markdown("**Data source** [wikipedia:](https://en.wikipedia.org/wiki/List_of_S%26P_500_companies)")

st.sidebar.header("User Input Features")
#Scrapping du tableau wikipedia


@st.cache_data
def load_data():
    url = "https://en.wikipedia.org/wiki/List_of_S%26P_500_companies"
    #Addd a User to avoid beung blocked by wikipedia
    headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/58.0.3029.110 Safari/537.3'}
    req=urllib.request.Request(url, headers=headers)

    with urllib.request.urlopen(req) as response:
        html = response.read()   

    #Extract the first table (S&P 500 companies)
    df = pd.read_html(html, header=0)[0]
    return df

df = load_data()

st.write(df)
sector=df.groupby("GICS Sector")

#Sidbar sector selection
sorted_sector_unique = sorted(df["GICS Sector"].unique())
selected_sector = st.sidebar.multiselect("Sector", sorted_sector_unique)

#Filtrer les data
df_selected_sector = df[(df["GICS Sector"].isin(selected_sector))]
st.header("Display Companies in Selected Sector")
st.write("Data Dimension: " \
        + str(df_selected_sector.shape[0]) + " rows and " \
        + str(df_selected_sector.shape[1]) + " columns.")

#Yahoo finance
try :
    data = yf.download(
        tickers=list(df_selected_sector[:10].Symbol),
        period="ytd",
        interval="1d",
        group_by='ticker',
        auto_adjust=True
    )
except:
    print("No selected sector")

#Plot closing price
def price_plot(symbol):
    df = pd.DataFrame(data[symbol]['Close'])
    df['Date'] = df.index
    fig, ax = plt.subplots()
    ax.fill_between(df['Date'], df['Close'], color='skyblue')
    ax.plot(df['Date'], df['Close'], color='skyblue')
    plt.xticks(rotation=90)
    plt.title(symbol, fontweight='bold')
    plt.xlabel("Date", fontweight='bold')
    plt.ylabel("Closing Price", fontweight='bold')
    return st.pyplot(plt)


num_companies = st.sidebar.slider("Number of Companies", 1, 5)
if st.button("Show Plots"):
    st.header("Stock Closing Price")
    for i in list(df_selected_sector.Symbol)[:num_companies]:
        price_plot(i)