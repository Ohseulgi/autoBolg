import feedparser
from collections import Counter
import re

# ================================
# RSS 수집
# ================================
RSS_URLS = [
    "https://www.kmib.co.kr/rss/data/kmibPolRss.xml",
    "https://www.mk.co.kr/rss/30200030/"
    "http://www.hani.co.kr/rss/politics/",
    "http://www.yonhapnewstv.co.kr/category/news/politics/feed/"
]

def fetch_rss_articles():
    articles = []
    for url in RSS_URLS:
        try:
            feed = feedparser.parse(url)
            for entry in feed.entries:
                articles.append({
                    "title": entry.title,
                    "summary": entry.summary if "summary" in entry else ""
                })
        except Exception as e:
            print("RSS Error:", e)
    return articles

# ================================
# 불용어 목록
# ================================
STOPWORDS = set([
    "이", "가", "은", "는", "도", "의", "을", "를", "에", "과", "와", "으로", "로", 
    "하다", "있다", "되다", "하다", "것", "수", "중", "및", "또한", "것", "속보", "뉴스", "찾은", "발표", "아닌"
])

# ================================
# 상위 단어 + 이유 추출 (불용어 제거)
# ================================
def top_words_with_reason(articles, top_n=5):
    all_words = []
    for article in articles:
        # 1. 특수문자 제거 (숫자 제외)
        clean_title = re.sub(r"[^\w\s가-힣]", "", article['title'])
        # 2. 공백 기준으로 단어 분리
        words = [w for w in clean_title.split() if len(w) > 1]
        # 3. 불용어 제거
        meaningful_words = [w for w in words if w not in STOPWORDS]
        all_words.extend(meaningful_words)
    
    counter = Counter(all_words)
    most_common = counter.most_common(top_n)
    
    # JSON 구조로 변환: {"topic": 단어, "reason": 설명}
    result = []
    for word, freq in most_common:
        result.append({
            "topic": word,
            "reason": f"기사 제목에서 {freq}회 등장"
        })
    return result

# ================================
# 실행
# ================================
if __name__ == "__main__":
    articles = fetch_rss_articles()
    print(f"RSS 기사 수집 완료: {len(articles)}개\n")
    
    print("기사 제목 목록:")
    for i, article in enumerate(articles, 1):
        print(f"({i}/{len(articles)}) {article['title']}")
    print()

    top_words = top_words_with_reason(articles)
    print("상위 단어 5개 + 이유 (불용어 제거):")
    import json
    print(json.dumps(top_words, ensure_ascii=False, indent=2))
