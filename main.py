"""나만의 프롬프트 관리 (My Prompt Manager)

AI 프롬프트를 카테고리별로 정리하고 검색·즐겨찾기로 관리하는 콘솔 프로그램.
필수 기능은 외부 라이브러리 없이 파이썬 기본 문법만 사용한다.
"""

import sys
import json
import os

# Windows 콘솔(cp949)에서도 한글/이모지가 깨지지 않도록 입출력을 UTF-8로 설정
try:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stdin.reconfigure(encoding="utf-8")
except Exception:
    pass

# 프롬프트 카테고리 목록
CATEGORIES = ["텍스트 생성", "이미지 생성", "영상 생성", "페르소나", "자동화", "기타"]

# 목록에 없는 카테고리를 불러왔을 때 대신 넣을 값
FALLBACK_CATEGORY = CATEGORIES[-1]  # "기타"

# 파일 경로와 출력 개수 (한곳에 모아 두어 바꿀 때 여기만 고친다)
DATA_FILE = "prompts.json"
EXPORT_DIR = "export"
EXPORT_FILE = "prompts.md"
TOP_N = 5  # 조회수 TOP 목록에 보여줄 개수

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


def show_menu():
    """메인 메뉴를 출력한다."""
    print("\n=== 나만의 프롬프트 관리 ===")
    print("1. 프롬프트 추가")
    print("2. 프롬프트 목록")
    print("3. 카테고리별 조회")
    print("4. 프롬프트 검색")
    print("5. 프롬프트 상세 보기")
    print("6. 즐겨찾기 관리")
    print("7. 즐겨찾기 목록")
    print("--- 보너스 ---")
    print("8. 프롬프트 수정")
    print("9. 프롬프트 삭제")
    print("10. 조회수 TOP 목록")
    print("11. JSON 파일로 저장")
    print("12. JSON에서 불러오기")
    print("13. 카테고리별 Markdown 내보내기")
    print("0. 종료")
    print("(입력 가능한 번호: 0 ~ 13)")


def ask(label):
    """input()을 감싸, 입력이 끝나면(EOF) 오류 없이 프로그램을 마친다.

    파일이나 파이프로 입력을 넣어 실행할 때 입력이 먼저 소진되면
    input()은 EOFError를 내며 프로그램이 비정상 종료된다. 이를 막는다.
    """
    try:
        return input(label)
    except EOFError:
        print("\n입력이 끝나 프로그램을 종료합니다.")
        sys.exit(0)


def input_nonempty(label):
    """비어 있지 않은 값을 받을 때까지 반복 입력받는다."""
    while True:
        value = ask(label).strip()
        if value:
            return value
        print("※ 값을 입력해주세요.")


def to_index(text):
    """번호 문자열을 정수로 바꾼다. 숫자가 아니면 None을 돌려준다.

    isdigit()만으로는 부족하다. '²'처럼 isdigit()은 True인데 int()가
    ValueError를 내는 문자가 있어, 그대로 두면 번호 입력 한 번에
    프로그램이 통째로 죽는다.
    """
    try:
        return int(text)
    except ValueError:
        return None


def input_number(label, max_value):
    """1 ~ max_value 범위의 번호를 입력받는다.

    범위를 벗어나거나 숫자가 아니면 안내를 출력하고 None을 반환한다.
    각 기능에 흩어져 있던 번호 검사를 한곳으로 모은 헬퍼다.
    """
    number = to_index(ask(label).strip())
    if number is not None and 1 <= number <= max_value:
        return number
    print("※ 올바른 번호를 입력해주세요.")
    return None


def choose_category(current=None):
    """카테고리 목록을 출력하고 번호로 선택받는다.

    CATEGORIES에 없는 값이 저장되지 않도록 올바른 번호가 나올 때까지 반복한다.
    current를 주면 빈 값 입력 시 기존 카테고리를 그대로 유지한다. (수정 기능용)
    """
    print("\n카테고리 선택:")
    for i, cat in enumerate(CATEGORIES, 1):
        print(f"{i}) {cat}")
    label = f"선택(번호, Enter 시 유지 [{current}]): " if current else "선택(번호): "
    while True:
        choice = ask(label).strip()
        if not choice and current:
            return current
        number = to_index(choice)
        if number is not None and 1 <= number <= len(CATEGORIES):
            return CATEGORIES[number - 1]
        print(f"※ 1 ~ {len(CATEGORIES)} 사이의 번호를 입력해주세요.")


def find_by_title(prompts, title):
    """제목이 같은(대소문자·앞뒤 공백 무시) 프롬프트를 모두 찾아 반환한다."""
    key = title.strip().lower()
    return [p for p in prompts if p["title"].strip().lower() == key]


def add_prompt(prompts):
    """새 프롬프트를 등록한다. (제목/내용/카테고리 입력, 즐겨찾기 기본 False)

    제목 중복은 허용하되, 실수로 같은 프롬프트를 두 번 넣는 것을 막기 위해
    같은 제목이 이미 있으면 등록 전에 한 번 확인한다.
    """
    print("\n=== 프롬프트 추가 ===")
    title = input_nonempty("제목: ")

    duplicates = find_by_title(prompts, title)
    if duplicates:
        print(f"\n※ 같은 제목의 프롬프트가 이미 {len(duplicates)}개 있습니다:")
        for p in duplicates:
            print(f"   - [{p['category']}] {p['title']}")
        answer = ask("그래도 새 프롬프트로 추가할까요? (y/n): ").strip().lower()
        if answer != "y":
            print("추가를 취소했습니다.")
            return

    content = input_nonempty("내용: ")

    category = choose_category()

    prompts.append({
        "title": title,
        "content": content,
        "category": category,
        "favorite": False,
        "views": 0,
    })
    print(f"\n'{title}' 프롬프트가 추가되었습니다!")


def show_list(prompts):
    """저장된 모든 프롬프트를 번호와 함께 출력한다. (제목/카테고리/즐겨찾기)"""
    print("\n=== 프롬프트 목록 ===")
    if not prompts:
        print("등록된 프롬프트가 없습니다.")
        return
    for i, p in enumerate(prompts, 1):
        star = " ⭐" if p["favorite"] else ""
        print(f"{i}. [{p['category']}] {p['title']}{star}")
    print(f"\n총 {len(prompts)}개의 프롬프트")


def show_by_category(prompts):
    """카테고리를 선택하면 해당 카테고리의 프롬프트만 출력한다."""
    print("\n=== 카테고리별 조회 ===")
    for i, cat in enumerate(CATEGORIES, 1):
        print(f"{i}) {cat}")
    number = input_number("선택: ", len(CATEGORIES))
    if number is None:
        return
    category = CATEGORIES[number - 1]
    matched = [p for p in prompts if p["category"] == category]
    print(f"\n[{category}] 카테고리 프롬프트:")
    if not matched:
        print("해당 카테고리에 프롬프트가 없습니다.")
        return
    for i, p in enumerate(matched, 1):
        star = " ⭐" if p["favorite"] else ""
        print(f"{i}. {p['title']}{star}")
    print(f"\n총 {len(matched)}개의 프롬프트")


def search_prompt(prompts):
    """키워드로 제목 또는 내용에 포함된 프롬프트를 검색한다."""
    print("\n=== 프롬프트 검색 ===")
    keyword = ask("검색어: ").strip()
    if not keyword:
        print("※ 검색어를 입력해주세요.")
        return
    key = keyword.lower()
    matched = [p for p in prompts
               if key in p["title"].lower() or key in p["content"].lower()]
    print("\n검색 결과:")
    if not matched:
        print(f"'{keyword}'에 대한 검색 결과가 없습니다.")
        return
    for i, p in enumerate(matched, 1):
        star = " ⭐" if p["favorite"] else ""
        print(f"{i}. [{p['category']}] {p['title']}{star}")
    print(f"\n{len(matched)}개의 프롬프트를 찾았습니다.")


def show_detail(prompts):
    """번호를 입력하면 해당 프롬프트의 전체 내용을 출력한다. (조회수 1 증가)"""
    print("\n=== 프롬프트 상세 보기 ===")
    if not prompts:
        print("등록된 프롬프트가 없습니다.")
        return
    number = input_number("번호 입력: ", len(prompts))
    if number is None:
        return
    p = prompts[number - 1]
    p["views"] += 1  # 보너스: 조회수 기록
    line = "─" * 30
    print(line)
    print(f"제목: {p['title']}")
    print(f"카테고리: {p['category']}")
    print(f"즐겨찾기: {'⭐' if p['favorite'] else '해제됨'}")
    print(f"조회수: {p['views']}")
    print(line)
    print("내용:")
    print(p["content"])
    print(line)


def manage_favorite(prompts):
    """번호를 입력해 즐겨찾기를 추가/해제(토글)한다."""
    print("\n=== 즐겨찾기 관리 ===")
    if not prompts:
        print("등록된 프롬프트가 없습니다.")
        return
    number = input_number("프롬프트 번호 입력: ", len(prompts))
    if number is None:
        return
    p = prompts[number - 1]
    p["favorite"] = not p["favorite"]
    if p["favorite"]:
        print(f"'{p['title']}' 프롬프트를 즐겨찾기에 추가했습니다!")
    else:
        print(f"'{p['title']}' 프롬프트를 즐겨찾기에서 해제했습니다.")


def show_favorites(prompts):
    """즐겨찾기된 프롬프트만 모아서 출력한다."""
    print("\n=== 즐겨찾기 목록 ===")
    favorites = [p for p in prompts if p["favorite"]]
    if not favorites:
        print("즐겨찾기한 프롬프트가 없습니다.")
        return
    for i, p in enumerate(favorites, 1):
        print(f"{i}. [{p['category']}] {p['title']} ⭐")
    print(f"\n총 {len(favorites)}개의 즐겨찾기")


# ────────── 보너스 기능 ──────────
def edit_prompt(prompts):
    """번호를 입력해 프롬프트의 제목/내용/카테고리를 수정한다. (보너스)"""
    print("\n=== 프롬프트 수정 ===")
    if not prompts:
        print("등록된 프롬프트가 없습니다.")
        return
    number = input_number("수정할 번호 입력: ", len(prompts))
    if number is None:
        return
    p = prompts[number - 1]
    print("(그대로 두려면 빈 값으로 Enter)")
    new_title = ask(f"새 제목 [{p['title']}]: ").strip()
    new_content = ask("새 내용: ").strip()
    if new_title:
        p["title"] = new_title
    if new_content:
        p["content"] = new_content
    p["category"] = choose_category(p["category"])
    print("수정되었습니다.")


def delete_prompt(prompts):
    """번호를 입력해 프롬프트를 삭제한다. (보너스)"""
    print("\n=== 프롬프트 삭제 ===")
    if not prompts:
        print("등록된 프롬프트가 없습니다.")
        return
    number = input_number("삭제할 번호 입력: ", len(prompts))
    if number is None:
        return
    removed = prompts.pop(number - 1)
    print(f"'{removed['title']}' 프롬프트를 삭제했습니다.")


def show_top_views(prompts):
    """조회수 기준 상위 프롬프트를 출력한다. (보너스)"""
    print("\n=== 조회수 TOP 목록 ===")
    if not prompts:
        print("등록된 프롬프트가 없습니다.")
        return
    ranked = sorted(prompts, key=lambda p: p["views"], reverse=True)
    for i, p in enumerate(ranked[:TOP_N], 1):
        print(f"{i}. [{p['category']}] {p['title']} (조회수 {p['views']})")


# ────────── 보너스: 영속화(JSON) 및 내보내기(Markdown) ──────────
def normalize_loaded(item):
    """불러온 항목 하나를 프로그램이 기대하는 형태로 맞춘다.

    JSON 파일은 손으로 고칠 수 있어 필드가 빠지거나 타입이 다를 수 있다.
    제목·내용이 없으면 프롬프트로 볼 수 없으므로 None을 돌려주고,
    나머지 필드는 기본값으로 채워 이후 기능이 KeyError 없이 돌게 한다.
    """
    title = item.get("title")
    content = item.get("content")
    if not isinstance(title, str) or not title.strip():
        return None
    if not isinstance(content, str):
        return None
    category = item.get("category")
    views = item.get("views")
    return {
        # 앞뒤 공백을 남기면 목록에서 줄이 어긋나 보이고, 제목 비교(find_by_title)가
        # 이미 strip 기준이라 저장값과 비교값이 달라진다.
        "title": title.strip(),
        "content": content,
        # 목록에 없는 카테고리는 카테고리별 조회에서 영영 안 잡히므로 '기타'로 옮긴다
        "category": category if category in CATEGORIES else FALLBACK_CATEGORY,
        "favorite": bool(item.get("favorite", False)),
        "views": views if isinstance(views, int) and views >= 0 else 0,
    }


def save_to_json(prompts):
    """현재 프롬프트 전체를 JSON 파일로 저장한다. (보너스)"""
    print("\n=== JSON 파일로 저장 ===")
    try:
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(prompts, f, ensure_ascii=False, indent=2)
    except OSError as e:
        print(f"※ 저장에 실패했습니다: {e}")
        return
    print(f"'{DATA_FILE}'에 {len(prompts)}개를 저장했습니다.")


def load_from_json(prompts):
    """JSON 파일에서 프롬프트를 불러와 현재 목록을 대체한다. (보너스)"""
    print("\n=== JSON에서 불러오기 ===")
    if not os.path.exists(DATA_FILE):
        print(f"'{DATA_FILE}' 파일이 없습니다. 먼저 저장해주세요.")
        return
    # 파일이 깨졌거나 형식이 다르면 프로그램을 멈추지 않고
    # 안내만 출력한 뒤 현재 메모리 데이터를 그대로 유지한다.
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            loaded = json.load(f)
    except (json.JSONDecodeError, UnicodeDecodeError, OSError) as e:
        print(f"※ '{DATA_FILE}'을 읽을 수 없습니다: {e}")
        print("  현재 프롬프트 목록을 그대로 유지합니다.")
        return
    if not isinstance(loaded, list) or not all(isinstance(p, dict) for p in loaded):
        print(f"※ '{DATA_FILE}'의 형식이 올바르지 않습니다. (프롬프트 목록이 아님)")
        print("  현재 프롬프트 목록을 그대로 유지합니다.")
        return

    # 항목마다 필수 필드를 채워 둔다. 이 단계를 거치지 않으면
    # 필드가 빠진 항목이 그대로 들어가 목록 출력에서 KeyError가 난다.
    cleaned = []
    dropped = 0
    fixed_category = 0
    for item in loaded:
        normalized = normalize_loaded(item)
        if normalized is None:
            dropped += 1
            continue
        if normalized["category"] != item.get("category"):
            fixed_category += 1
        cleaned.append(normalized)

    if not cleaned:
        print(f"※ '{DATA_FILE}'에서 쓸 수 있는 프롬프트를 찾지 못했습니다.")
        print("  현재 프롬프트 목록을 그대로 유지합니다.")
        return

    prompts.clear()
    prompts.extend(cleaned)
    print(f"'{DATA_FILE}'에서 {len(prompts)}개를 불러왔습니다.")
    if dropped:
        print(f"  (제목·내용이 없는 항목 {dropped}개는 건너뛰었습니다)")
    if fixed_category:
        print(f"  (목록에 없는 카테고리 {fixed_category}개를 '{FALLBACK_CATEGORY}'로 옮겼습니다)")


def export_markdown(prompts):
    """전체 프롬프트를 카테고리별 Markdown 파일로 내보낸다. (보너스)"""
    print("\n=== 카테고리별 Markdown 내보내기 ===")
    if not prompts:
        print("내보낼 프롬프트가 없습니다.")
        return
    path = os.path.join(EXPORT_DIR, EXPORT_FILE)
    # 카테고리는 추가(choose_category)와 불러오기(normalize_loaded) 양쪽에서
    # CATEGORIES 안의 값으로 보장되므로, 이 목록만 돌면 빠지는 항목이 없다.
    try:
        os.makedirs(EXPORT_DIR, exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write("# 나만의 프롬프트 모음\n\n")
            for cat in CATEGORIES:
                items = [p for p in prompts if p["category"] == cat]
                if not items:
                    continue
                f.write(f"## {cat}\n\n")
                for p in items:
                    star = " ⭐" if p["favorite"] else ""
                    f.write(f"### {p['title']}{star}\n\n{p['content']}\n\n")
    except OSError as e:
        print(f"※ 내보내기에 실패했습니다: {e}")
        return
    print(f"'{path}'로 내보냈습니다.")


def main():
    """프로그램 진입점. 메뉴를 반복 출력하고 사용자의 선택을 처리한다."""
    # DEFAULT_PROMPTS를 복사해 작업용 리스트로 사용한다. (프로그램 실행 중에만 유지)
    prompts = [dict(p) for p in DEFAULT_PROMPTS]
    while True:
        show_menu()
        choice = ask("선택: ").strip()
        if choice == "0":
            print("프로그램을 종료합니다. 안녕히 가세요!")
            break
        elif choice == "1":
            add_prompt(prompts)
        elif choice == "2":
            show_list(prompts)
        elif choice == "3":
            show_by_category(prompts)
        elif choice == "4":
            search_prompt(prompts)
        elif choice == "5":
            show_detail(prompts)
        elif choice == "6":
            manage_favorite(prompts)
        elif choice == "7":
            show_favorites(prompts)
        elif choice == "8":
            edit_prompt(prompts)
        elif choice == "9":
            delete_prompt(prompts)
        elif choice == "10":
            show_top_views(prompts)
        elif choice == "11":
            save_to_json(prompts)
        elif choice == "12":
            load_from_json(prompts)
        elif choice == "13":
            export_markdown(prompts)
        else:
            print("※ 올바른 번호를 입력해주세요.")


if __name__ == "__main__":
    main()
