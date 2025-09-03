# scrape_reddit_full_fast.py
# Faster Reddit scraper for regional subreddits

import praw
import pandas as pd
import os
from dotenv import load_dotenv

# Load .env
load_dotenv()

def scrape_reddit_full():
    # Create data folder if not exists
    os.makedirs("data", exist_ok=True)

    reddit = praw.Reddit(
        client_id=os.getenv("REDDIT_CLIENT_ID"),
        client_secret=os.getenv("REDDIT_CLIENT_SECRET"),
        user_agent=os.getenv("REDDIT_USER_AGENT", "regional_internet_culture_script")
    )

    # Regional subreddits (no r/ prefix)
    subreddits = [
        "TamilNadu", "TamilMemes",
        "Kolkata", "BengaliMemes",
        "Marathi", "MumbaiMemes",
        "Kerala", "Hyderabad",
        "Punjab", "Gujarat", "Karnataka"
    ]

    # Brands to analyze
    brands = ["Zomato", "Swiggy", "Cadbury"]

    data = []

    for sub in subreddits:
        subreddit = reddit.subreddit(sub)
        for brand in brands:
            print(f"Scraping '{brand}' from subreddit '{sub}'...")
            try:
                for post in subreddit.search(brand, limit=30):  # reduced limit
                    try:
                        # Collect only top 5 comments
                        post.comments.replace_more(limit=0)
                        comments = [comment.body for comment in post.comments[:5]]

                        data.append([
                            sub,
                            brand,
                            post.title,
                            post.selftext,
                            post.score,
                            post.num_comments,
                            post.created_utc,
                            comments
                        ])
                    except Exception as e:
                        print(f"Skipping a post in {sub} due to error: {e}")
            except Exception as e:
                print(f"Error searching {brand} in {sub}: {e}")

    # Save to CSV
    df = pd.DataFrame(data, columns=[
        "Subreddit", "Brand", "Title", "Post_Text", "Upvotes", "Num_Comments", "Timestamp", "Comments"
    ])
    df.to_csv("data/reddit_full_data_fast.csv", index=False)
    print("Reddit full data saved to data/reddit_full_data_fast.csv")

if __name__ == "__main__":
    scrape_reddit_full()
