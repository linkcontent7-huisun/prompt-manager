# 개발 환경 설정 및 Git 작업 증빙

과제 요구사항의 개발 환경 설정과 Git 명령어 사용을 실제 터미널에서 실행한 기록입니다.
모든 출력은 실행 결과를 그대로 옮긴 것입니다.

- 실행 환경: Windows 11
- 저장소: https://github.com/linkcontent7-huisun/prompt-manager

---

## 1. Python 설치 확인

### 1-1. Python 버전 확인

```console
$ python -V
Python 3.11.15
```

요구사항인 **Python 3.10 이상**을 충족합니다.

### 1-2. 간단한 코드 실행

```console
$ python -c "print('Hello')"
Hello
```

VS Code에서 `.py` 파일을 생성하고 실행하는 것도 동일하게 확인했습니다.

### 1-3. VS Code 설정

| 항목 | 상태 |
|---|---|
| Python 확장(Extension) | 설치됨 |
| Korean Language Pack | 설치됨 (선택 항목) |
| 인터프리터 | Python 3.11.15 선택됨 |

---

## 2. Git 설치 및 초기 설정

### 2-1. Git 버전 확인

```console
$ git --version
git version 2.55.0.windows.3
```

### 2-2. 사용자 정보 설정

```console
$ git config user.name
linkcontent7-huisun

$ git config user.email
linkcontent7@gmail.com
```

설정에 사용한 명령어:

```bash
git config --global user.name "linkcontent7-huisun"
git config --global user.email "linkcontent7@gmail.com"
```

여기서 설정하는 이름·이메일은 **커밋에 기록되는 작성자 정보**입니다.
GitHub은 이 이메일로 커밋을 계정에 연결하므로, **저장소를 소유한 계정에 등록된 이메일과 같아야**
커밋이 내 계정 활동으로 집계됩니다.

### 2-3. 기본 브랜치 이름을 main으로 설정

```console
$ git config init.defaultBranch
main
```

설정에 사용한 명령어:

```bash
git config --global init.defaultBranch main
```

### 2-4. GitHub 연동 확인

```console
$ git remote -v
origin  https://github.com/linkcontent7-huisun/prompt-manager.git (fetch)
origin  https://github.com/linkcontent7-huisun/prompt-manager.git (push)
```

VS Code에서 GitHub 계정으로 로그인했으며, `push` / `pull`이 인증 없이 정상 동작하는 것으로 연동을 확인했습니다.

---

## 3. 저장소 초기화 및 원격 연결

프로젝트를 시작할 때 실행한 순서입니다.

```bash
# 1. 로컬 저장소 생성
git init

# 2. 원격 저장소 연결
git remote add origin https://github.com/linkcontent7-huisun/prompt-manager.git

# 3. 첫 커밋
git add README.md .gitignore
git commit -m "chore: 프로젝트 초기 설정 (README, .gitignore)"

# 4. 원격으로 업로드
git push -u origin main
```

### .gitignore 설정

불필요한 파일이 저장소에 올라가지 않도록 아래 항목을 제외했습니다.

```gitignore
# Python
__pycache__/
*.py[cod]
*.egg-info/
.venv/
venv/

# 편집기 / IDE
.vscode/
.idea/

# OS
.DS_Store
Thumbs.db

# 런타임 생성 데이터 (보너스: JSON 저장 / Markdown 내보내기)
prompts.json
export/
```

`prompts.json`은 사용자가 저장한 개인 프롬프트 데이터이므로 저장소에 포함하지 않습니다.

---

## 4. 공개 저장소 clone 테스트

`clone` 명령을 익히기 위해 GitHub 공개 샘플 저장소를 내려받고 구조와 로그를 확인했습니다.

### 4-1. clone 실행

```console
$ git clone https://github.com/octocat/Hello-World.git
Cloning into 'Hello-World'...
remote: Enumerating objects: 13, done.
remote: Total 13 (delta 0), reused 0 (delta 0), pack-reused 13
Receiving objects: 100% (13/13), done.
Resolving deltas: 100% (2/2), done.
```

### 4-2. 내려받은 폴더 구조 확인

```console
$ ls -la Hello-World/
total 5
drwxr-xr-x 1 noh hui sun 197121  0 Aug  4 11:12 .
drwxr-xr-x 1 noh hui sun 197121  0 Aug  4 11:12 ..
drwxr-xr-x 1 noh hui sun 197121  0 Aug  4 11:12 .git
-rw-r--r-- 1 noh hui sun 197121 14 Aug  4 11:12 README
```

`.git` 폴더가 함께 내려받아진 것을 확인했습니다. 이 폴더에 전체 커밋 이력이 들어 있어서, clone만으로도 원격 저장소의 모든 버전 기록을 그대로 가져오게 됩니다.

### 4-3. 커밋 로그 확인

```console
$ cd Hello-World
$ git log --oneline
7fd1a60 Merge pull request #6 from Spaceghost/patch-1
7629413 New line at end of file. --Signed off by Spaceghost
553c207 first commit
```

병합(Merge) 커밋이 이력에 어떻게 남는지 실제 저장소에서 확인할 수 있었습니다.
확인 후 테스트 폴더는 삭제했습니다.

---

## 5. 브랜치 생성 및 병합

`프롬프트 목록` 기능을 별도 브랜치에서 작업한 뒤 `main`으로 병합했습니다.

```bash
# 1. 브랜치 생성 및 이동
git checkout -b feature/prompt-list

# 2. 기능 구현 후 커밋
git add main.py
git commit -m "feat: 프롬프트 목록 조회 기능 구현"

# 3. main으로 복귀
git checkout main

# 4. 병합
git merge feature/prompt-list
```

### 브랜치 목록

```console
$ git branch -a
  feature/prompt-list
* main
  remotes/origin/HEAD -> origin/main
  remotes/origin/feature/prompt-list
  remotes/origin/main
```

`feature/prompt-list` 브랜치도 원격에 올려 두어, GitHub 저장소의 브랜치 목록에서 직접 확인할 수 있습니다.

병합 결과는 아래 `git log --graph` 출력의 `5157be4 merge:` 부분에서 갈라졌다 합쳐지는 모양으로 확인할 수 있습니다.

---

## 6. 커밋 이력 (git log --oneline --graph)

```console
$ git log --oneline --graph
* 26083c2 docs: 동명 항목·충돌 처리 규칙을 README에 명시
* 6330def feat: 제목이 중복되는 프롬프트 등록 시 확인 절차 추가
* 8a7995e feat: 카테고리 선택을 목록 안으로 제한하고 수정 시에도 변경 가능하게 함
* f1f86c7 refactor: 번호 입력 검증을 input_number() 헬퍼로 중앙화
* 3cfc770 fix: 파일 오류·입력 종료 시 프로그램이 비정상 종료되던 문제 해결
* c92a5e0 docs: README 상단의 중복 저장소 링크 제거
* ab0079d docs: 커밋 이력 및 커밋 개수를 최신 상태로 갱신
* d89fa1f docs: 개발 환경 설정 및 프로그램 실행 결과를 마크다운 문서로 추가
* dacdee2 fix: 파이프 입력 시 한글이 깨지던 stdin 인코딩 문제 해결
* 36113af docs: README 보강 - 설계 근거·데이터 스키마·Git 규칙 문서화
* ebb3a62 chore: 개발환경·프로그램 실행·git log 그래프 스크린샷 추가
* 807b576 feat: 메뉴에 입력 가능한 번호 범위(0~13) 안내 추가
* 285f6a8 docs: README 작성 (프로그램 설명·실행법·기능·카테고리·코드구조)
* c775ee6 feat: 보너스 - JSON 저장/불러오기 및 카테고리별 Markdown 내보내기
* aadb793 feat: 보너스 - 프롬프트 수정/삭제 및 조회수 TOP 목록
* 9b4c7e0 feat: 즐겨찾기 추가/해제 및 즐겨찾기 목록 기능 구현
* ccac402 feat: 프롬프트 상세 보기 기능 구현 (+ 조회수 기록)
* 0b72b8b feat: 프롬프트 검색 기능 구현
* ef79f31 feat: 카테고리별 조회 기능 구현
*   5157be4 merge: feature/prompt-list (프롬프트 목록 기능) 병합
|\
| * 6e616d7 feat: 프롬프트 목록 조회 기능 구현
|/
* 963aacd feat: 프롬프트 추가 기능 구현
* 3c93421 fix: Windows 콘솔 UTF-8 출력 설정 (이모지 인코딩 오류 해결)
* c01bc32 feat: 메뉴 출력 및 메인 루프 구현
* c11725a feat: 기본 프롬프트 데이터 및 카테고리 정의
* 6e277cf chore: 프로젝트 초기 설정 (README, .gitignore)
```

기능 단위로 나눈 커밋이 **27개 이상**(요구 기준 10개 이상)이며, `5157be4`에서 브랜치 병합 이력을 확인할 수 있습니다.
`|\`로 갈라졌다가 `|/`로 다시 합쳐지는 모양이 `feature/prompt-list` 브랜치를 만들어 작업한 뒤 `main`으로 병합한 흔적입니다.
(위 출력은 문서 작성 시점의 스냅샷이며, 최신 상태는 저장소에서 `git log --oneline --graph`로 확인할 수 있습니다.)

---

## 7. 사용한 Git 명령어 정리

과제에서 요구한 8개 명령어를 모두 1회 이상 사용했습니다.

| 명령어 | 하는 일 | 이 프로젝트에서 사용한 시점 |
|---|---|---|
| `init` | 폴더를 Git 저장소로 만든다. `.git` 폴더가 생기며 이때부터 변경 이력을 추적한다 | 프로젝트 시작 시 1회 |
| `add` | 변경한 파일을 커밋 대상(스테이징 영역)에 올린다. 어떤 변경을 이번 커밋에 포함할지 고르는 단계 | 매 커밋 전 |
| `commit` | 스테이징된 변경을 하나의 버전으로 기록한다. 메시지로 변경 의도를 남긴다 | 기능 완성 시마다, 총 27회 이상 |
| `push` | 로컬 커밋을 GitHub 원격 저장소로 업로드한다 | 기능 병합 후 |
| `pull` | 원격 저장소의 변경 사항을 로컬로 가져와 병합한다 | 작업 시작 전 동기화 |
| `checkout` | 브랜치를 전환하거나(`-b`와 함께) 새로 만든다 | `feature/prompt-list` 작업 시 |
| `merge` | 다른 브랜치의 변경 사항을 현재 브랜치로 합친다 | `feature/prompt-list` → `main` |
| `clone` | 원격 저장소 전체를 이력까지 통째로 복제한다 | `octocat/Hello-World` 테스트 |

### Git이 필요한 이유

- **되돌릴 수 있다**: 잘못 고쳤을 때 이전 커밋으로 돌아갈 수 있어, 파일을 `main_최종.py`, `main_최종2.py`처럼 복사해 두지 않아도 된다.
- **변경 이유가 남는다**: 커밋 메시지를 보면 언제 무엇을 왜 바꿨는지 추적할 수 있다.
- **동시에 작업할 수 있다**: 브랜치로 작업을 나누면 완성되지 않은 기능이 안정 버전(`main`)을 망가뜨리지 않는다.
- **백업과 공유가 된다**: GitHub에 올려두면 컴퓨터가 고장 나도 코드가 남고, 다른 사람과 공유할 수 있다.
