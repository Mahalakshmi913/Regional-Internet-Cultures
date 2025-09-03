# scrape_youtube_full.py
# Scrapes YouTube videos + comments for Indian brands in regional languages

from googleapiclient.discovery import build
import pandas as pd
import os

def scrape_youtube_full():
    os.makedirs("data", exist_ok=True)
    
    api_key = "AIzaSyAYSeK8RLoxcTX1_oW7vET433TFCG4Ez-Y"
    youtube = build('youtube', 'v3', developerKey="AIzaSyAYSeK8RLoxcTX1_oW7vET433TFCG4Ez-Y")

    queries = [
        "Zomato Tamil", "Zomato Bengali", "Zomato Marathi",
        "Swiggy Tamil", "Swiggy Bengali", "Swiggy Marathi",
        "Cadbury Tamil", "Cadbury Bengali", "Cadbury Marathi"
    ]

    video_data = []
    comment_data = []

    for q in queries:
        request = youtube.search().list(
            part="snippet",
            q=q,
            type="video",
            maxResults=25,  # increased sample size
            regionCode="IN"
        )
        response = request.execute()

        for item in response["items"]:
            video_id = item["id"]["videoId"]
            video_title = item["snippet"]["title"]
            published_at = item["snippet"]["publishedAt"]
            description = item["snippet"].get("description", "")

            # Fetch video statistics
            stats_request = youtube.videos().list(
                part="statistics",
                id=video_id
            )
            stats_response = stats_request.execute()
            stats = stats_response["items"][0]["statistics"]

            view_count = stats.get("viewCount", 0)
            like_count = stats.get("likeCount", 0)
            comment_count = stats.get("commentCount", 0)

            video_data.append([
                q, video_id, video_title, description,
                published_at, view_count, like_count, comment_count
            ])

            # Fetch top 5 comments for regional context
            try:
                comments_request = youtube.commentThreads().list(
                    part="snippet",
                    videoId=video_id,
                    maxResults=5,
                    order="relevance"
                )
                comments_response = comments_request.execute()
                for c in comments_response.get("items", []):
                    comment_text = c["snippet"]["topLevelComment"]["snippet"]["textDisplay"]
                    comment_data.append([video_id, comment_text])
            except:
                continue

    # Save to CSV
    df_videos = pd.DataFrame(video_data, columns=[
        "Query", "VideoID", "Title", "Description", "PublishedAt",
        "ViewCount", "LikeCount", "CommentCount"
    ])
    df_videos.to_csv("data/youtube_videos_full.csv", index=False)

    df_comments = pd.DataFrame(comment_data, columns=["VideoID", "Comment"])
    df_comments.to_csv("data/youtube_comments_full.csv", index=False)

    print("YouTube videos and comments saved!")

if __name__ == "__main__":
    scrape_youtube_full()
