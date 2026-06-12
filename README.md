# 📰 Send Top 5 Telugu News to Your Email

I grew up reading news in Telugu, and even after moving abroad, I still miss starting my day with headlines in my mother tongue. Opening multiple news websites every morning felt unnecessary, so I thought:

**Why not automate it?**

This small hobby project scrapes the Andhra Jyothi homepage, picks the top 5 news articles, filters out categories I'm not interested in (devotional, astrology, crime, etc.), generates a concise Telugu summary for each article, and sends everything directly to my inbox.

Now I get a quick morning digest in Telugu without having to browse through dozens of articles.

## ✨ Features

* 📰 Scrapes the Andhra Jyothi homepage for the latest headlines (You can use any website or scale it to scrape from multiple sites)
* 🎯 Filters out devotional, astrology, and crime-related articles
* ✍️ Generates concise Telugu summaries (100–150 words)
* 📧 Sends a beautifully formatted email with Telugu headlines and summaries
* 🤖 Fully automated and easy to schedule
<img width="1896" height="755" alt="image" src="https://github.com/user-attachments/assets/bf390ee8-9e49-4995-aca4-9f68c5338185" />

## 🚀 Getting Started

1. Copy `.env.example` to `.env`
2. Fill in your SMTP credentials and recipient email address
3. Install the dependencies:

```bash
pip install -r requirements.txt
```

4. Run the agent:

```bash
python -m send_top_5_news_agent.scrape_and_send
```

or

```bash
python send_top_5_news_agent/scrape_and_send.py
```

## 🔒 Privacy

This repository does **not** contain any real credentials or personal information. Please keep your `.env` file private and never commit it to Git.

---

Built as a fun weekend project for anyone who enjoys reading news in Telugu and wants a simple, automated morning digest delivered straight to their inbox.
