# app_final.py
import streamlit as st
import pandas as pd
import plotly.express as px
from wordcloud import WordCloud
import matplotlib.pyplot as plt

st.set_page_config(page_title="Regional Brand Insights", layout="wide")
st.title("🌐 Regional Digital Culture & Brand Engagement")

# --- Load Data ---
@st.cache_data
def load_data():
    reddit_df = pd.read_csv("data/reddit_full_data_fast.csv")
    youtube_df = pd.read_csv("data/youtube_videos_full.csv")
    youtube_comments_df = pd.read_csv("data/youtube_comments_full.csv")
    google_time_df = pd.read_csv("data/google_trends_time.csv")

    # Extract Brand from Query
    youtube_df['Brand'] = youtube_df['Query'].apply(
        lambda x: 'Zomato' if 'Zomato' in x else ('Swiggy' if 'Swiggy' in x else 'Cadbury')
    )
    # Extract Region from Query
    youtube_df['Region'] = youtube_df['Query'].apply(
        lambda x: 'Tamil' if 'Tamil' in x else ('Bengali' if 'Bengali' in x else ('Marathi' if 'Marathi' in x else 'All'))
    )

    # Add Brand columns to google_time_df if not present
    for brand in ['Zomato', 'Swiggy', 'Cadbury']:
        if brand not in google_time_df.columns:
            google_time_df[brand] = 0

    return reddit_df, youtube_df, youtube_comments_df, google_time_df

reddit_df, youtube_df, youtube_comments_df, google_time_df = load_data()

# --- Sidebar Filters ---
st.sidebar.title("Filters")
brands = st.sidebar.multiselect("Select Brand(s)", options=reddit_df["Brand"].unique(), default=reddit_df["Brand"].unique())
subreddits = st.sidebar.multiselect("Select Subreddit / Region", options=reddit_df["Subreddit"].unique(), default=reddit_df["Subreddit"].unique())

# -------------------
# 1️⃣ Reddit Engagement (Grouped Bar)
# -------------------
st.header("1️⃣ Reddit Engagement Across Subreddits")
reddit_filtered = reddit_df[(reddit_df["Brand"].isin(brands)) & (reddit_df["Subreddit"].isin(subreddits))]
reddit_grouped = reddit_filtered.groupby(["Subreddit","Brand"]).agg({"Upvotes":"sum","Num_Comments":"sum"}).reset_index()
reddit_grouped["Total_Engagement"] = reddit_grouped["Upvotes"] + reddit_grouped["Num_Comments"]

fig_reddit = px.bar(
    reddit_grouped,
    x="Subreddit",
    y="Total_Engagement",
    color="Brand",
    barmode="group",
    title="Reddit Engagement by Subreddit and Brand",
    labels={"Total_Engagement":"Total Engagement"}
)
st.plotly_chart(fig_reddit, use_container_width=True)

# -------------------
# 2️⃣ YouTube Views (Grouped Bar)
# -------------------
st.header("2️⃣ YouTube Views by Brand and Region")
youtube_filtered = youtube_df[youtube_df["Brand"].isin(brands)]
youtube_grouped = youtube_filtered.groupby(["Region","Brand"]).agg({"ViewCount":"sum"}).reset_index()

fig_youtube = px.bar(
    youtube_grouped,
    x="Region",
    y="ViewCount",
    color="Brand",
    barmode="group",
    title="YouTube Views Across Brands & Regions",
    labels={"ViewCount":"Views"}
)
st.plotly_chart(fig_youtube, use_container_width=True)

# -------------------
# 3️⃣ Google Trends Over Time (Line Chart)
# -------------------
st.header("3️⃣ Google Trends Over Time")
google_filtered = google_time_df  # Already filtered for brands via columns

# Melt into long format
google_long = google_filtered.melt(id_vars=["date"], value_vars=["Zomato","Swiggy","Cadbury"],
                                   var_name="Brand", value_name="Interest")

# Plot line chart
fig_trends = px.line(
    google_long,
    x="date",
    y="Interest",
    color="Brand",
    title="Google Trends Over Time for Selected Brands"
)
st.plotly_chart(fig_trends, use_container_width=True)

# -------------------
# 4️⃣ Cross-Platform Engagement (Grouped Bar)
# -------------------
st.header("4️⃣ Cross-Platform Engagement Comparison")
reddit_sum = reddit_df.groupby('Brand')['Upvotes'].sum().reset_index()
youtube_sum = youtube_df.groupby('Brand')['ViewCount'].sum().reset_index()

# Sum Google Trends values
google_sum = google_time_df[['Zomato','Swiggy','Cadbury']].sum().reset_index()
google_sum.columns = ['Brand','Google_Interest']

cross_df = pd.DataFrame({
    'Brand': reddit_sum['Brand'],
    'Reddit_Engagement': reddit_sum['Upvotes'],
    'YouTube_Views': youtube_sum['ViewCount'],
    'Google_Interest': google_sum['Google_Interest']
})

fig_cross = px.bar(
    cross_df,
    x='Brand',
    y=['Reddit_Engagement','YouTube_Views','Google_Interest'],
    barmode='group',
    color_discrete_sequence=px.colors.qualitative.Pastel,
    title="Cross-Platform Engagement Comparison"
)
st.plotly_chart(fig_cross, use_container_width=True)

# -------------------
# 5️⃣ YouTube Comments Wordcloud
# -------------------
st.header("5️⃣ Wordcloud of YouTube Comments (Regional Culture)")
youtube_comments_filtered = youtube_comments_df[youtube_comments_df["VideoID"].isin(youtube_filtered["VideoID"])]
text = " ".join(youtube_comments_filtered["Comment"].astype(str))

if text.strip():
    wordcloud = WordCloud(width=800, height=400, background_color="white").generate(text)
    fig_wc, ax = plt.subplots(figsize=(10,5))
    ax.imshow(wordcloud, interpolation='bilinear')
    ax.axis("off")
    st.pyplot(fig_wc)
else:
    st.info("No comments available for selected filters.")
