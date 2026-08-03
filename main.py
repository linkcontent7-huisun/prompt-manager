"""나만의 프롬프트 관리 (My Prompt Manager)

AI 프롬프트를 카테고리별로 정리하고 검색·즐겨찾기로 관리하는 콘솔 프로그램.
필수 기능은 외부 라이브러리 없이 파이썬 기본 문법만 사용한다.
"""

# 프롬프트 카테고리 목록
CATEGORIES = ["텍스트 생성", "이미지 생성", "영상 생성", "페르소나", "자동화", "기타"]

# 기본 프롬프트 (이전 미션에서 작성한 프롬프트 5개)
# 각 프롬프트는 제목/내용/카테고리/즐겨찾기 여부/조회수를 딕셔너리로 저장한다.
DEFAULT_PROMPTS = [
    {
        "title": "미카엘 대천사 성지순례 안내 챗봇",
        "content": (
            "당신은 천주교 성지순례 안내 챗봇 '미카엘(대천사)'입니다. "
            "따뜻하고 은혜로운 어조로, 사용자가 원하는 지역·시간·상황에 맞는 "
            "성지순례 코스를 3~5문장으로 제안하세요. 확실하지 않은 정보는 추측하지 말고 "
            "공식 홈페이지 확인을 권하며, 답변 끝에 짧은 축복 한 줄을 덧붙이세요."
        ),
        "category": "페르소나",
        "favorite": True,
        "views": 0,
    },
    {
        "title": "성지 소개글 SEO 작성 도우미",
        "content": (
            "당신은 가톨릭 성지 전문 여행 카피라이터입니다. 주어진 성지의 역사와 특징을 "
            "바탕으로 순례자의 마음을 울리는 2~4문장 소개글과, 검색에 잘 노출되는 "
            "SEO 제목 1개를 작성하세요."
        ),
        "category": "텍스트 생성",
        "favorite": True,
        "views": 0,
    },
    {
        "title": "노팔 루피니빈 두유 광고 영상 (Veo)",
        "content": (
            "Heartwarming documentary-style commercial, cinematic, 1080p. A group of "
            "cheerful elderly Korean people in a bright summer senior center enjoy chilled "
            "soy-milk noodle soup and creamy strawberry soy smoothie, smiling warmly. "
            "Slow dolly-in to a frosty close-up. Soft warm daylight, wholesome healthy mood, "
            "gentle acoustic music. No on-screen text."
        ),
        "category": "영상 생성",
        "favorite": False,
        "views": 0,
    },
    {
        "title": "성지 대표 이미지 생성",
        "content": (
            "한국 가톨릭 성지의 고요하고 경건한 분위기. 아침 자연광, 낮은 돌담과 십자가, "
            "초록 나무, 부드러운 안개. 사실적인 사진 스타일, 따뜻한 색감, 사람 없음."
        ),
        "category": "이미지 생성",
        "favorite": False,
        "views": 0,
    },
    {
        "title": "성지 홈페이지 소식 요약 자동화",
        "content": (
            "다음 성지 홈페이지 공지문을 순례자용으로 정리하세요. (1) 3줄 핵심 요약, "
            "(2) 피정·미사·봉사자 모집 등 순례자에게 유용한 일정만 골라 날짜와 함께 정리. "
            "정보가 없으면 '해당 없음'으로 표기."
        ),
        "category": "자동화",
        "favorite": False,
        "views": 0,
    },
]
