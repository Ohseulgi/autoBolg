import feedparser
import os
import re
import json
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

# ================================
# OpenAI API 설정
# ================================
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# ================================
# RSS 수집
# ================================
RSS_URLS = [
    "https://www.kmib.co.kr/rss/data/kmibPolRss.xml",
    "https://www.mk.co.kr/rss/30200030/",
    "http://www.hani.co.kr/rss/politics/",
    "http://www.yonhapnewstv.co.kr/category/news/politics/feed/"
]

def fetch_rss_titles():
    titles = []
    for url in RSS_URLS:
        try:
            feed = feedparser.parse(url)
            for entry in feed.entries:
                titles.append(entry.title)
        except Exception as e:
            print("RSS Error:", e)
    return titles

# ================================
# GPT에 제목 보내서 주제 선정
# ================================
def generate_post_topics(titles):
    title_text = "\n".join(f"- {t}" for t in titles[:20])  # 상위 20개 제목만 사용
    
    prompt = f"""
다음은 오늘 수집된 정치 뉴스 기사 제목입니다:

{title_text}

위 제목들을 보고 오늘 블로그 포스트에 쓸 정치 주제 3~5개를 선정해 주세요.
조건:
1) JSON 리스트 형식으로 출력
2) 각 항목에 "topic" (주제명)과 "reason" (선정 이유) 포함
3) 중복되는 주제는 제거
"""

    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.5
        )

        # GPT-4o-mini 객체 접근 수정
        content = response.choices[0].message.content
        # topics = json.loads(content)
        
        # 코드 블록 제거 후 JSON 파싱
        clean_content = re.sub(r"^```json|```$", "", content, flags=re.MULTILINE).strip()
        topics = json.loads(clean_content)
        return topics

    except json.JSONDecodeError as e:
        print("JSON Parse Error:", e)
        print("Raw Response:", content)
        return None
    except Exception as e:
        print("API 호출 오류:", e)
        return None

# ================================
# 실행
# ================================
if __name__ == "__main__":
    titles = fetch_rss_titles()
    print(f"RSS 기사 제목 수집 완료: {len(titles)}개")

    topics = generate_post_topics(titles)
    if topics:
        print("\n오늘 포스트용 주제 후보:")
        print(json.dumps(topics, ensure_ascii=False, indent=2))
    else:
        print("주제 후보를 생성할 수 없습니다.")
