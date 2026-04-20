import streamlit as st
import requests
import pandas as pd
import re
from datetime import datetime

st.set_page_config(page_title="TikTok Winning Product Finder", layout="wide")

st.title("🔥 TikTok Winning Product Finder (PRO)")

# Input keyword
keyword = st.text_input("Nhập keyword (ví dụ: massage gun, pet toy, posture corrector):")

def fake_tiktok_search(keyword):
    """
    Demo data (vì TikTok không cho scrape trực tiếp)
    Sau này có thể thay bằng API thật / scraper nâng cao
    """
    data = [
        {
            "title": f"{keyword} - viral video 1",
            "views": 1200000,
            "likes": 85000,
            "comments": 1200,
            "shares": 3000,
            "link": "https://tiktok.com/example1"
        },
        {
            "title": f"{keyword} - trending ad 2",
            "views": 800000,
            "likes": 50000,
            "comments": 900,
            "shares": 1500,
            "link": "https://tiktok.com/example2"
        },
        {
            "title": f"{keyword} - product demo 3",
            "views": 300000,
            "likes": 20000,
            "comments": 400,
            "shares": 700,
            "link": "https://tiktok.com/example3"
        }
    ]
    return data

def calculate_score(video):
    score = 0

    # Views score
    if video["views"] > 1000000:
        score += 5
    elif video["views"] > 500000:
        score += 3
    else:
        score += 1

    # Engagement rate
    engagement = (video["likes"] + video["comments"] + video["shares"]) / video["views"]

    if engagement > 0.08:
        score += 5
    elif engagement > 0.05:
        score += 3
    else:
        score += 1

    return round(score, 2)

def detect_product(title):
    title = title.lower()

    keywords = [
        "massage", "toy", "corrector", "cleaner", "brush",
        "fan", "lamp", "pillow", "pet", "fitness"
    ]

    for k in keywords:
        if k in title:
            return k

    return "unknown"

if st.button("🚀 Find Winning Products"):
    if not keyword:
        st.warning("Vui lòng nhập keyword")
    else:
        data = fake_tiktok_search(keyword)

        results = []
        for video in data:
            score = calculate_score(video)
            product = detect_product(video["title"])

            results.append({
                "Title": video["title"],
                "Views": video["views"],
                "Likes": video["likes"],
                "Comments": video["comments"],
                "Shares": video["shares"],
                "Product Type": product,
                "Score": score,
                "Link": video["link"]
            })

        df = pd.DataFrame(results)
        df = df.sort_values(by="Score", ascending=False)

        st.success("Done!")

        st.subheader("🔥 Winning Videos")
        st.dataframe(df)

        st.subheader("🏆 Top Picks")
        st.dataframe(df.head(3))

        csv = df.to_csv(index=False).encode('utf-8')
        st.download_button("📥 Download CSV", csv, "tiktok_winning_products.csv", "text/csv")
