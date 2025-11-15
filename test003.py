import json
from openai import OpenAI
from dotenv import load_dotenv
import os

load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# ================================
# 저장된 topics.json 불러오기
# ================================
def load_topics():
    with open("topics.json", "r", encoding="utf-8") as f:
        return json.load(f)

def generate_blog_post(topic_item):
    topic = topic_item["topic"]
    reason = topic_item["reason"]

    prompt = f"""
당신은 정치 전문 블로거입니다.

오늘의 주제:
"{topic}"

선정 이유:
"{reason}"

지시사항:
1) 독자가 이해하기 쉽게 서론–본론–결론 구조로 작성
2) 객관적 사실 기반으로 설명
3) 전문적이지만 너무 딱딱하지 않게
4) 1500~2000자 분량
5) SEO 최적화(키워드 반복)

블로그 포스트를 작성하세요.
"""

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.7
    )

    # 객체 접근 방식
    return response.choices[0].message.content


if __name__ == "__main__":
    topics = load_topics()
    
    # 예시: 첫 번째 주제로 포스트 작성
    post = generate_blog_post(topics[1])

    print("\n========== 생성된 포스트 ==========\n")
    print(post)
