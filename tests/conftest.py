"""테스트 공용 준비물.

이 프로그램은 콘솔 대화형이라 `input()` 을 가짜로 바꿔 끼운다.
파일을 쓰는 기능은 작업 폴더를 임시 폴더로 옮겨 실제 파일에 손대지 않는다.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import main as app  # noqa: E402


@pytest.fixture
def answers(monkeypatch):
    """정해진 답을 순서대로 돌려주는 가짜 input().

    답이 떨어지면 EOFError 를 낸다 — 실제로 파이프 입력이 소진됐을 때와 같다.
    """

    def install(*values):
        queue = list(values)
        asked: list[str] = []

        def fake_input(label=""):
            asked.append(label)
            if not queue:
                raise EOFError
            return queue.pop(0)

        monkeypatch.setattr("builtins.input", fake_input)
        return asked

    return install


@pytest.fixture
def prompts():
    """기본 프롬프트 5개를 복사해 준다. 원본을 건드리지 않는다."""
    return [dict(p) for p in app.DEFAULT_PROMPTS]


@pytest.fixture
def workdir(tmp_path, monkeypatch):
    """파일을 쓰는 기능이 임시 폴더에서 돌게 한다."""
    monkeypatch.chdir(tmp_path)
    return tmp_path
