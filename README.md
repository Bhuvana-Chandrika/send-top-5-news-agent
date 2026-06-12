# Send top 5 news to your email agent

I love my mother tongue and I miss reading news in it. So I created this small hobby agent that scrapes
the Andhra Jyothi homepage, collects the top 5 headlines (Telugu), and emails a short summary for each.

Features
- Scrapes Andhra Jyothi for candidate articles
- Filters out devotional/astrology/crime items
- Produces short (100–150 word) summaries from the article body (Telugu)
- Sends a composed UTF-8 email containing Telugu headlines and Telugu summaries

Getting started
1. Copy `.env.example` to `.env` and fill your SMTP credentials and recipient address.
2. Install dependencies: `pip install -r requirements.txt`
3. Run: `python -m send_top_5_news_agent.scrape_and_send` or `python send-top-5-news-agent/scrape_and_send.py`

Privacy
- This repository contains no real credentials. Do not commit a `.env` file with secrets.

License: MIT
