import feedparser
import os
import json
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

# ================================
# 0. OpenAI API 설정
# ================================
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# ================================
# 1. 정치 관련 키워드 필터 기준
# ================================
POLITICAL_KEYWORDS = [
    "정치", "여당", "야당", "대통령", "총리",
    "국회", "선거", "후보", "의원", "정당", "민주당", "국민의힘",
    "부총리", "장관", "청와대", "대선", "총선", "지방선거",
]

def is_political_keyword(word: str):
    return any(k in word for k in POLITICAL_KEYWORDS)

# ================================
# 2. 정치 RSS 수집
# ================================
RSS_URLS = [
    "https://www.kmib.co.kr/rss/data/kmibPolRss.xml",
    "https://www.mk.co.kr/rss/30200030/"
]

def fetch_rss_articles():
    articles = []
    for url in RSS_URLS:
        try:
            feed = feedparser.parse(url)
            for entry in feed.entries:
                summary = entry.summary if "summary" in entry else ""
                articles.append({
                    "title": entry.title,
                    "summary": summary,
                    "link": entry.link
                })
        except Exception as e:
            print("RSS Error:", e)

    return articles

# ================================
# 3. 뉴스 기반 GPT 분석
# ================================
def generate_topics(articles):
    news_text = "\n".join(
        [f"- {a['title']} / {a['summary']}" for a in articles[:20]]
    )

    prompt = f"""
다음은 오늘의 정치 뉴스 헤드라인/요약 목록입니다:

{news_text}

위 데이터를 기반으로 오늘의 정치 이슈 3~5개를 선정하세요:

조건:
1) 반드시 실존 뉴스 기반으로 작성
2) 중복/너무 광범위한 주제는 제거
3) 간단한 설명(reason)을 포함
4) JSON 리스트 형태로 출력

출력 형식 예:
[
  {{
    "topic": "주제명",
    "reason": "이 주제를 선정한 이유"
  }},
  ...
]
"""

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.4
    )

    try:
        content = response.choices[0].message["content"]
        return json.loads(content)
    except Exception as e:
        print("JSON Parse Error:", e)
        print("Raw:", content)
        return None

# ================================
# 4. 실행 함수
# ================================
def run_topic_selector():
    print("📰 RSS 수집 중…")
    articles = fetch_rss_articles()
    print(f"RSS 기사 수집 완료: {len(articles)}개")

    print("🤖 GPT로 오늘의 정치 주제 분석 중…")
    topics = generate_topics(articles)

    print("\n🎯 오늘의 최종 정치 주제 목록:")
    print(json.dumps(topics, ensure_ascii=False, indent=2))

    return topics

if __name__ == "__main__":
    run_topic_selector()
