"""프롬프트 관리 프로그램.

콘솔 대화형이라 `input()` 을 가짜로 바꿔 끼우고, 파일 기능은 임시 폴더에서 돌린다.
주로 시험하는 것은 **잘못된 입력과 깨진 파일** — 정상 경로는 손으로 여러 번 돌려 봤지만
이쪽은 그러기 어렵다.
"""

from __future__ import annotations

import json

import pytest

import main as app


# ---------------------------------------------------------------------------
# 번호 입력 — 회귀
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("text,expected", [("1", 1), ("13", 13), ("０", 0), ("٣", 3)])
def test_숫자는_그대로_읽는다(text, expected):
    """전각 숫자와 아라비아-인도 숫자도 int() 가 읽는다."""
    assert app.to_index(text) == expected


@pytest.mark.parametrize("text", ["²", "½", "abc", "", "1.5", "１２３abc"])
def test_숫자가_아니면_None_을_돌려준다(text):
    """`²` 는 isdigit() 이 True 인데 int() 는 ValueError 를 낸다.

    고치기 전에는 이 문자 하나로 프로그램이 통째로 죽었다.
    """
    assert app.to_index(text) is None


def test_이상한_문자를_넣어도_죽지_않고_다시_묻는다(answers, capsys):
    """input_number 는 안내를 출력하고 None 을 돌려줘야 한다."""
    answers("²")
    assert app.input_number("번호: ", 5) is None
    assert "올바른 번호" in capsys.readouterr().out


def test_범위를_벗어난_번호는_거부한다(answers):
    answers("99")
    assert app.input_number("번호: ", 5) is None


def test_카테고리_선택도_이상한_문자에_죽지_않는다(answers):
    """고치기 전에는 여기서도 같은 이유로 터졌다."""
    answers("²", "2")
    assert app.choose_category() == app.CATEGORIES[1]


def test_카테고리_선택에서_엔터는_기존_값을_지킨다(answers):
    answers("")
    assert app.choose_category(current="페르소나") == "페르소나"


# ---------------------------------------------------------------------------
# 제목 찾기와 추가
# ---------------------------------------------------------------------------


def test_제목은_대소문자와_공백을_무시하고_찾는다(prompts):
    prompts.append({"title": "Test Prompt", "content": "c", "category": "기타",
                    "favorite": False, "views": 0})
    assert len(app.find_by_title(prompts, "  test prompt  ")) == 1


def test_같은_제목이_있으면_확인을_구한다(answers, prompts, capsys):
    before = len(prompts)
    answers("성지 대표 이미지 생성", "n")
    app.add_prompt(prompts)

    assert len(prompts) == before, "취소하면 추가하지 않는다"
    assert "이미 1개 있습니다" in capsys.readouterr().out


def test_확인하면_같은_제목도_추가한다(answers, prompts):
    before = len(prompts)
    answers("성지 대표 이미지 생성", "y", "새 내용", "1")
    app.add_prompt(prompts)

    assert len(prompts) == before + 1
    assert prompts[-1]["category"] == app.CATEGORIES[0]
    assert prompts[-1]["views"] == 0 and prompts[-1]["favorite"] is False


# ---------------------------------------------------------------------------
# 불러오기 — 깨진 파일을 견디는가
# ---------------------------------------------------------------------------


def test_필드가_빠진_항목은_기본값으로_채운다():
    """JSON 은 손으로 고칠 수 있어 필드가 빠지거나 타입이 다를 수 있다."""
    result = app.normalize_loaded({"title": "제목", "content": "내용"})
    assert result == {"title": "제목", "content": "내용", "category": "기타",
                      "favorite": False, "views": 0}


def test_제목_앞뒤_공백을_정리한다():
    """공백을 남기면 목록에서 줄이 어긋나고, 제목 비교(strip 기준)와도 달라진다."""
    assert app.normalize_loaded({"title": "  제목  ", "content": "c"})["title"] == "제목"


@pytest.mark.parametrize("bad", [
    {"content": "내용만 있음"},
    {"title": "   ", "content": "c"},
    {"title": "제목", "content": 123},
    {"title": 5, "content": "c"},
])
def test_제목이나_내용이_없으면_버린다(bad):
    assert app.normalize_loaded(bad) is None


def test_목록에_없는_카테고리는_기타로_옮긴다():
    """그대로 두면 카테고리별 조회에서 영영 안 잡힌다."""
    assert app.normalize_loaded(
        {"title": "t", "content": "c", "category": "요리"}
    )["category"] == "기타"


def test_음수_조회수는_0으로_되돌린다():
    assert app.normalize_loaded({"title": "t", "content": "c", "views": -5})["views"] == 0


def test_깨진_JSON_을_읽어도_현재_목록을_지킨다(workdir, prompts, capsys):
    """읽기에 실패했다고 이미 가진 것까지 잃으면 안 된다."""
    (workdir / app.DATA_FILE).write_text("{ 깨진 파일", encoding="utf-8")
    before = list(prompts)

    app.load_from_json(prompts)

    assert prompts == before
    assert "그대로 유지" in capsys.readouterr().out


def test_배열이_아니면_거부한다(workdir, prompts, capsys):
    (workdir / app.DATA_FILE).write_text('{"title": "객체 하나"}', encoding="utf-8")
    before = list(prompts)
    app.load_from_json(prompts)

    assert prompts == before
    assert "형식이 올바르지 않습니다" in capsys.readouterr().out


def test_쓸_수_있는_항목이_하나도_없으면_지키다(workdir, prompts, capsys):
    (workdir / app.DATA_FILE).write_text('[{"content": "제목 없음"}]', encoding="utf-8")
    before = list(prompts)
    app.load_from_json(prompts)

    assert prompts == before
    assert "쓸 수 있는 프롬프트를 찾지 못했습니다" in capsys.readouterr().out


def test_파일이_없으면_안내만_한다(workdir, prompts, capsys):
    before = list(prompts)
    app.load_from_json(prompts)
    assert prompts == before
    assert "파일이 없습니다" in capsys.readouterr().out


# ---------------------------------------------------------------------------
# 저장 → 불러오기 왕복
# ---------------------------------------------------------------------------


def test_저장했다_불러오면_그대로_돌아온다(workdir, prompts, capsys):
    """왕복이 깨지면 저장 기능이 있으나 마나다."""
    app.save_to_json(prompts)
    restored = []
    app.load_from_json(restored)

    assert restored == prompts


def test_불러오면_현재_목록을_대체한다(workdir, prompts):
    app.save_to_json(prompts)
    current = [{"title": "임시", "content": "c", "category": "기타",
                "favorite": False, "views": 0}]
    app.load_from_json(current)

    assert len(current) == len(prompts)
    assert "임시" not in [p["title"] for p in current]


# ---------------------------------------------------------------------------
# Markdown 내보내기
# ---------------------------------------------------------------------------


def test_카테고리별로_묶어_내보낸다(workdir, prompts, capsys):
    app.export_markdown(prompts)
    text = (workdir / app.EXPORT_DIR / app.EXPORT_FILE).read_text(encoding="utf-8")

    assert text.startswith("# 나만의 프롬프트 모음")
    assert "## 페르소나" in text
    for p in prompts:
        assert f"### {p['title']}" in text or f"### {p['title']} ⭐" in text


def test_즐겨찾기에는_별을_붙인다(workdir, prompts):
    app.export_markdown(prompts)
    text = (workdir / app.EXPORT_DIR / app.EXPORT_FILE).read_text(encoding="utf-8")
    starred = [p["title"] for p in prompts if p["favorite"]]
    assert starred, "기본 데이터에 즐겨찾기가 있어야 이 검사가 의미 있다"
    for title in starred:
        assert f"### {title} ⭐" in text


def test_빈_카테고리는_제목을_만들지_않는다(workdir):
    """항목이 없는 카테고리까지 찍으면 문서가 빈 껍데기로 길어진다."""
    only_one = [{"title": "t", "content": "c", "category": "기타",
                 "favorite": False, "views": 0}]
    app.export_markdown(only_one)
    text = (workdir / app.EXPORT_DIR / app.EXPORT_FILE).read_text(encoding="utf-8")

    assert "## 기타" in text
    assert "## 페르소나" not in text


def test_내보낼_것이_없으면_파일을_만들지_않는다(workdir, capsys):
    app.export_markdown([])
    assert not (workdir / app.EXPORT_DIR).exists()
    assert "내보낼 프롬프트가 없습니다" in capsys.readouterr().out


# ---------------------------------------------------------------------------
# 입력이 끊겼을 때
# ---------------------------------------------------------------------------


def test_입력이_끝나면_조용히_종료한다(answers, capsys):
    """파이프로 입력을 넣어 실행할 때 입력이 먼저 소진되는 상황."""
    answers()
    with pytest.raises(SystemExit) as caught:
        app.ask("무엇이든: ")
    assert caught.value.code == 0
    assert "입력이 끝나" in capsys.readouterr().out
