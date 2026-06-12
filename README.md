📰 Send Top 5 News to Your Email (In Your Mother Tongue)

I grew up reading news in Telugu and even after moving abroad, I miss starting my day with headlines in my mother tongue. Opening multiple news websites every morning felt unnecessary, so I thought:

**Why not automate it?**

This small hobby project scrapes the Andhra Jyothi homepage, picks the top 5 news articles, filters out categories I'm not interested in (devotional, astrology, crime, etc.), generates concise summaries, and sends everything directly to my inbox.

The best part: this can be adapted to any language or “mother tongue” by simply changing the source and prompt configuration.

Now I get a quick morning digest in Telugu (or any language you configure) without having to browse through dozens of articles.

✨ Features
📰 Scrapes the Andhra Jyothi homepage for the latest headlines (can be extended to multiple news sources)
🌍 Language-flexible design — easily configurable to generate summaries in your mother tongue or preferred language
🎯 Filters out unwanted categories like devotional, astrology, and crime
✍️ Generates concise AI-powered summaries (100–150 words per article)
📧 Sends a beautifully formatted email with headlines and summaries
🤖 Fully automated and schedulable (cron / cloud functions / local scheduler)
<img width="1896" height="755" alt="image" src="https://github.com/user-attachments/assets/bf390ee8-9e49-4995-aca4-9f68c5338185" />

🚀 Getting Started
Copy .env.example to .env
Fill in your SMTP credentials and recipient email address
Install dependencies:
pip install -r requirements.txt

Run the agent:
python -m send_top_5_news_agent.scrape_and_send

or

python send_top_5_news_agent/scrape_and_send.py
🌍 Customize for Your Mother Tongue

This project is designed to be language-agnostic:

Change the news source (scraper URL)
Update the summarization prompt to your preferred language
Adjust filtering rules as needed

👉 You can easily convert this into a daily news agent in your own mother tongue.

🔒 Privacy

This repository does not contain any real credentials or personal information. Please keep your .env file private and never commit it to Git.

