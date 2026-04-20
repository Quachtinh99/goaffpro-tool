import streamlit as st
import requests
from bs4 import BeautifulSoup
import pandas as pd
import re
import random
import time

st.set_page_config(page_title="Winning Product Finder", layout="wide")

st.title("🔥 Auto Winning Product Finder (GoAffPro + Ads Signal)")

# =============================
# CONFIG
# =============================

NICHES = ["pet", "fitness", "massage", "beauty", "bike", "outdoor", "health", "gadget"]

# =============================
# FUNCTIONS
# =============================

def get_html(url):
    try:
        headers = {"User-Agent": "Mozilla/5.0"}
        res = requests.get(url, headers=headers, timeout=10)
        return res.text
    except:
        return ""


def extract_products(html):
    soup = BeautifulSoup(html, "html.parser")
    text = soup.get_text(" ", strip=True)

    prices = re.findall(r"\$\d+(?:\.\d+)?", text)
    titles = text.split(".")[:5]

    products = []
    for i in range(min(len(prices), 5)):
        products.append({
            "title": titles[i] if i < len(titles) else "Unknown",
            "price": float(prices[i].replace("$", ""))
        })

    return products


def detect_niche(text):
    found = []
    for niche in NICHES:
        if niche in text.lower():
            found.append(niche)
    return ", ".join(found)


def extract_commission(text):
    matches = re.findall(r"(\d+)%", text)
    if matches:
        return int(matches[0])
    return 0


# 🔥 FAKE ADS SIGNAL (bạn sẽ upgrade sau)
def get_ads_signal(product_name):
    return random.randint(0, 5)  # giả lập số ads đang chạy


def get_trend_score(product_name):
    return random.randint(0, 5)  # giả lập trend


def score_product(price, commission, ads_signal, trend):
    score = 0

    # Price
    if price > 300:
        score += 3
    elif price > 100:
        score += 2

    # Commission
    if commission >= 30:
        score += 3
    elif commission >= 15:
        score += 2

    # Ads signal (quan trọng nhất)
    score += ads_signal * 2

    # Trend
    score += trend

    return score


def analyze_store(url):
    html = get_html(url)
    if not html:
        return []

    soup = BeautifulSoup(html, "html.parser")
    text = soup.get_text(" ", strip=True)

    niche = detect_niche(text)
    commission = extract_commission(text)

    products = extract_products(html)

    results = []

    for p in products:
        ads_signal = get_ads_signal(p["title"])
        trend = get_trend_score(p["title"])

        score = score_product(
            p["price"],
            commission,
            ads_signal,
            trend
        )

        results.append({
            "Store": url,
            "Product": p["title"],
            "Niche": niche,
            "Price ($)": p["price"],
            "Commission (%)": commission,
            "Ads Signal": ads_signal,
            "Trend": trend,
            "Score": score
        })

    return results


# =============================
# UI
# =============================

st.sidebar.header("⚙️ Input")

urls_input = st.sidebar.text_area(
    "Nhập list store GoAffPro",
    height=200
)

run_button = st.sidebar.button("🚀 Find Winning Products")

# =============================
# MAIN
# =============================

if run_button:
    urls = [u.strip() for u in urls_input.split("\n") if u.strip()]

    all_results = []
    progress = st.progress(0)

    for i, url in enumerate(urls):
        data = analyze_store(url)
        all_results.extend(data)

        progress.progress((i + 1) / len(urls))
        time.sleep(1)

    if all_results:
        df = pd.DataFrame(all_results)

        st.success("✅ Done!")

        st.subheader("🏆 Winning Products")
        df = df.sort_values(by="Score", ascending=False)

        st.dataframe(df, use_container_width=True)

        # Top products
        st.subheader("🔥 Top 10 Products")
        st.dataframe(df.head(10), use_container_width=True)

        # Download
        csv = df.to_csv(index=False).encode("utf-8")
        st.download_button(
            "📥 Download CSV",
            csv,
            "winning_products.csv",
            "text/csv"
        )
    else:
        st.error("❌ Không tìm được dữ liệu")