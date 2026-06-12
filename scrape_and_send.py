#!/usr/bin/env python3
"""Send top 5 news to your email agent

This hobby agent scrapes Andhra Jyothi and sends the top 5 headlines to your
email. It was created because I love my mother tongue and I miss reading news
in it — so I made an agent that collects headlines and emails them.

Usage:
  - Copy `.env.example` to `.env` and fill SMTP and recipient values.
  - Install requirements: `pip install -r requirements.txt`
  - Run: `python -m send_top_5_news_agent.scrape_and_send` or
    `python send-top-5-news-agent/scrape_and_send.py`
"""
from __future__ import annotations

import os
from urllib.parse import urljoin
import traceback

import requests
from bs4 import BeautifulSoup
from dotenv import load_dotenv
import smtplib
from email.message import EmailMessage
from email.header import Header
import re
import unicodedata
import time

load_dotenv()


def get_homepage(url: str) -> str:
    print(f"[debug] fetching homepage: {url}")
    resp = requests.get(url, timeout=10)
    resp.raise_for_status()
    encoding = resp.apparent_encoding or 'utf-8'
    print(f"[debug] fetched homepage, status: {resp.status_code}, size: {len(resp.content)}, encoding: {encoding}")
    return resp.content, encoding


def extract_articles(html_bytes: bytes, encoding: str, base_url: str, max_items: int = 10) -> list[dict]:
    soup = BeautifulSoup(html_bytes, "html.parser", from_encoding=encoding)
    links: list[dict] = []
    seen: set[str] = set()
    for a in soup.find_all("a"):
        text = " ".join(a.get_text(separator=" ", strip=True).split())
        href = a.get("href") or ""
        if not text or len(text) < 20:
            continue
        if href.startswith("#") or href.startswith("javascript:"):
            continue
        full = urljoin(base_url, href)
        if full in seen:
            continue
        if base_url.replace("https://", "").replace("http://", "") not in full:
            continue
        seen.add(full)
        links.append({"title": text, "url": full})
        if len(links) >= max_items:
            break
    return links


def is_relevant(title: str, url: str, snippet: str) -> bool:
    title_en = title.lower()
    text = f"{title_en} {url} {snippet}".lower()
    exclude = ["horoscope", "nivedana", "devotional", "astrology", "murder", "suicide", "crime", "police"]
    for ex in exclude:
        if ex in text:
            return False
    include = ["polit", "election", "minister", "government", "mp", "mla", "cricket", "football", "sport", "world", "international", "china", "us", "usa", "pakistan", "india", "ap", "telangana", "bjp", "congress", "assembly", "parliament", "business", "economy", "finance", "stock", "market", "breaking", "update"]
    for inc in include:
        if inc in text:
            return True
    url_path = url.lower()
    url_indicators = ["/international/", "/andhra-pradesh/", "/telangana/", "/sports/", "/business/", "/politics/", "/cricket/", "/world/"]
    for ui in url_indicators:
        if ui in url_path:
            return True
    return any(w in text for w in ["news", "breaking", "live", "updates"]) 


def summarize_text(text: str, min_words: int = 100, max_words: int = 150) -> str:
    if not text:
        return ""
    sentences = re.split(r'(?<=[.!?])\s+', text.strip())
    if not sentences:
        words = text.split()
        return " ".join(words[:max_words])
    summary_sentences = []
    word_count = 0
    for s in sentences:
        s_words = s.split()
        if not s_words:
            continue
        summary_sentences.append(s)
        word_count += len(s_words)
        if word_count >= min_words:
            break
    if word_count < min_words:
        extra = text.split()
        if len(extra) > max_words:
            return " ".join(extra[:max_words])
        return " ".join(extra)
    all_words = " ".join(summary_sentences).split()
    if len(all_words) > max_words:
        return " ".join(all_words[:max_words])
    return " ".join(all_words)


def fetch_snippet(url: str) -> str:
    try:
        print(f"[debug] fetching snippet from: {url}")
        r = requests.get(url, timeout=10)
        r.raise_for_status()
        enc = r.apparent_encoding or 'utf-8'
        soup = BeautifulSoup(r.content, "html.parser", from_encoding=enc)
        article = soup.find("article")
        p = None
        if article:
            p = article.find("p")
        if not p:
            for selector in [".article-body", ".article-content", "#content", ".story-body", ".story"]:
                el = soup.select_one(selector)
                if el:
                    p = el.find("p")
                    if p:
                        break
        if not p:
            p = soup.find("p")
        if p:
            txt = " ".join(p.get_text(separator=" ", strip=True).split())
            return txt[:400]
    except Exception:
        return ""
    return ""


def fix_mojibake(s: str) -> str:
    if not s:
        return s
    if any(x in s for x in ("Ã", "Â", "â", "à°", "à±")):
        try:
            recovered = s.encode("latin-1").decode("utf-8")
            recovered = recovered.replace("\u00a0", " ")
            return unicodedata.normalize("NFC", recovered)
        except Exception:
            pass
    return unicodedata.normalize("NFC", s)


def compose_email(items: list[dict]) -> tuple[str, str]:
    text_lines: list[str] = []
    html_lines: list[str] = []
    html_lines.append(f"<h2>Top {len(items)} Andhra Jyothi headlines</h2>")
    for i, item in enumerate(items, start=1):
        telugu_title = item.get("title", "")
        summary_tel = item.get("summary_en", "")
        url = item.get("url")
        meta = item.get("meta", "")
        html_lines.append(f"<h3>{i}. {telugu_title}</h3>")
        if meta:
            html_lines.append(f"<div style=\"color: #666; font-size:0.9em\">{meta}</div>")
        if summary_tel:
            html_lines.append(f"<p>{summary_tel}</p>")
        html_lines.append(f"<p><a href=\"{url}\">Original article</a></p>")
        html_lines.append("<hr/>")
        entry = f"{i}. {telugu_title}\n"
        if meta:
            entry += f"{meta}\n"
        entry += "\n"
        if summary_tel:
            entry += f"{summary_tel}\n"
        entry += f"{url}\n"
        text_lines.append(entry)
    html = "\n".join(html_lines)
    text = "\n\n".join(text_lines)
    return text, html


def send_email(subject: str, text_body: str, html_body: str, smtp_server: str, smtp_port: int, smtp_user: str, smtp_pass: str, sender: str, recipient: str) -> None:
    msg = EmailMessage()
    msg["Subject"] = str(Header(subject, "utf-8"))
    msg["From"] = sender
    msg["To"] = recipient
    msg.set_content(text_body, subtype="plain", charset="utf-8")
    msg.add_alternative(html_body, subtype="html", charset="utf-8")
    print(f"[debug] sending email via {smtp_server}:{smtp_port} from {sender} to {recipient}")
    try:
        if smtp_port == 465:
            print("[debug] connecting via SMTP_SSL...")
            with smtplib.SMTP_SSL(smtp_server, smtp_port, timeout=20) as server:
                print("[debug] connected (SSL), attempting login...")
                server.login(smtp_user, smtp_pass)
                print("[debug] login successful, sending message...")
                server.send_message(msg)
                print("[debug] send_message completed (SSL)")
        else:
            print("[debug] connecting via SMTP (starttls)...")
            with smtplib.SMTP(smtp_server, smtp_port, timeout=20) as server:
                print("[debug] connected, starting TLS...")
                server.starttls()
                print("[debug] TLS started, attempting login...")
                server.login(smtp_user, smtp_pass)
                print("[debug] login successful, sending message...")
                server.send_message(msg)
                print("[debug] send_message completed (starttls)")
        print("[debug] email sent successfully")
    except Exception:
        print("[debug] failed to send email:")
        print(traceback.format_exc())


def main() -> None:
    base_url = os.getenv("ANDHRA_JYOTHI_URL", "https://www.andhrajyothy.com")
    max_items = int(os.getenv("MAX_ITEMS", "5"))
    smtp_server = os.getenv("SMTP_SERVER")
    smtp_port = int(os.getenv("SMTP_PORT", "465"))
    smtp_user = os.getenv("SMTP_USER")
    smtp_pass = os.getenv("SMTP_PASSWORD")
    sender = os.getenv("SENDER_EMAIL", smtp_user)
    recipient = os.getenv("RECIPIENT_EMAIL")

    if not all([smtp_server, smtp_user, smtp_pass, recipient]):
        print("Please set SMTP_SERVER, SMTP_USER, SMTP_PASSWORD and RECIPIENT_EMAIL in the environment or .env file.")
        return

    print(f"[debug] SMTP server={smtp_server}, port={smtp_port}, user={smtp_user}, recipient={recipient}")

    try:
        homepage_content, homepage_encoding = get_homepage(base_url)
    except Exception:
        print("[debug] failed to fetch homepage:")
        print(traceback.format_exc())
        return

    candidates = extract_articles(homepage_content, homepage_encoding, base_url, max_items * 4)
    items: list[dict] = []
    for a in candidates:
        if len(items) >= max_items:
            break
        snippet = fetch_snippet(a["url"]) or ""
        if not is_relevant(a["title"], a["url"], snippet):
            print(f"[debug] skipping non-relevant article: {a['url']}")
            continue
        try:
            r = requests.get(a["url"], timeout=10)
            r.raise_for_status()
            enc = r.apparent_encoding or 'utf-8'
            soup = BeautifulSoup(r.content, "html.parser", from_encoding=enc)
            paragraphs = soup.find_all("p")
            body = " \n " .join([" ".join(p.get_text(separator=" ", strip=True).split()) for p in paragraphs])
        except Exception:
            body = snippet

        meta_line = ""
        try:
            if "Home »" in body:
                parts = body.split("|", 1)
                left = parts[0].strip()
                meta_line = left
                if len(parts) > 1:
                    time_part = parts[1].split("\n", 1)[0].strip()
                    if time_part:
                        meta_line = f"{meta_line} | {time_part}"
        except Exception:
            meta_line = ""

        body_clean = body
        try:
            if "Home »" in body:
                parts = body.split("|", 1)
                left = parts[0].strip()
                time_part = ""
                if len(parts) > 1:
                    time_part = parts[1].split("\n", 1)[0].strip()
                candidates = [left]
                if time_part:
                    candidates.insert(0, f"{left} | {time_part}")
                    candidates.insert(0, f"{left}|{time_part}")
                for c in candidates:
                    if c and c in body_clean:
                        body_clean = body_clean.replace(c, "", 1)
                        break
        except Exception:
            body_clean = body

        telugu_source = body_clean or snippet
        summary_tel = summarize_text(telugu_source, min_words=100, max_words=150)

        items.append({"title": a["title"], "url": a["url"], "summary_en": summary_tel, "meta": meta_line})

    for it in items:
        it["title"] = fix_mojibake(it.get("title", ""))
        it["summary_en"] = fix_mojibake(it.get("summary_en", ""))

    print(f"[debug] prepared {len(items)} items")
    for idx, it in enumerate(items, start=1):
        title_preview = it.get("title", "")[:80]
        print(f"[debug] item {idx}: title_tel={title_preview!r}, url={it.get('url')}")

    text_body, html_body = compose_email(items)
    subject = f"Send top 5 news to your email agent: top {len(items)} headlines"
    if os.getenv("DRY_RUN") in ("1", "true", "True"):
        out_path = os.path.join(os.path.dirname(__file__), "composed_email.txt")
        with open(out_path, "w", encoding="utf-8") as f:
            f.write("--- TEXT BODY ---\n")
            f.write(text_body)
            f.write("\n\n--- HTML BODY ---\n")
            f.write(html_body)
        print(f"[debug] composed email saved to {out_path}")
        print("--- TEXT BODY PREVIEW ---")
        print(text_body[:2000])
    else:
        send_email(subject, text_body, html_body, smtp_server, smtp_port, smtp_user, smtp_pass, sender, recipient)
        print("Email sent to", recipient)


if __name__ == "__main__":
    main()
