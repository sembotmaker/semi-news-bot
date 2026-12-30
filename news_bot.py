import os
import feedparser
import requests
from datetime import datetime, timedelta, timezone

# 1. 수집할 RSS 피드 목록
RSS_FEEDS = {
    "디일렉 - 반도체": "https://www.thelec.kr/rss/S1N2.xml",
    "디일렉 - 소재장비": "https://www.thelec.kr/rss/S1N3.xml",
    "Semiconductor Engineering": "https://semiengineering.com/feed/",
    "전자신문 - 전자/부품": "https://rss.etnews.com/06.xml",
    "EE Times": "https://www.eetimes.com/feed/",
}

# 2. 텔레그램 설정 (로컬 테스트용으로 직접 입력해 보기)
# ※ 나중에 GitHub에 올릴 때는 반드시 빈칸으로 두고 GitHub Secrets를 사용해야 합니다!
TELEGRAM_TOKEN = os.environ.get("TELEGRAM_TOKEN")
CHAT_ID = os.environ.get("TELEGRAM_CHAT_ID")

now = datetime.now(timezone.utc)
yesterday = now - timedelta(days=1)

def fetch_latest_news():
    messages = []
    today_str = (now + timedelta(hours=9)).strftime("%Y-%m-%d")
    messages.append(f"<b>[{today_str} 아침 반도체 브리핑]</b>\n")

    for name, url in RSS_FEEDS.items():
        feed = feedparser.parse(url)
        section_items = []

        for entry in feed.entries[:10]:
            if hasattr(entry, "published_parsed") and entry.published_parsed:
                pub_date = datetime(*entry.published_parsed[:6], tzinfo=timezone.utc)
                if pub_date < yesterday:
                    continue
            title = entry.get("title", "제목 없음")
            link = entry.get("link", "")
            section_items.append(f'• <a href="{link}">{title}</a>')

            if len(section_items) >= 3:
                break

        if section_items:
            messages.append(f"\n<b>▶ {name}</b>")
            messages.extend(section_items)

    return "\n".join(messages)

def send_telegram(text):
    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
    payload = {
        "chat_id": CHAT_ID,
        "text": text,
        "parse_mode": "HTML",
        "disable_web_page_preview": True,
    }
    response = requests.post(url, data=payload, timeout=10)
    response.raise_for_status()

if __name__ == "__main__":
    news_text = fetch_latest_news()
    send_telegram(news_text)
    print("텔레그램 전송 완료!")
