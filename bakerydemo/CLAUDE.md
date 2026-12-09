# bakerydemo 레거시 현대화 하네스

2022년에 멈춘 Wagtail 사이트(`Python 3.10.22` · `Django 4.0.10` · `Wagtail 2.16.3`, 테스트 0개)를 유저 기능과 외부 연동 API, DB 데이터를 그대로 유지한 채 목표 판(`Python 3.12` · `Django 6` · `Wagtail 8.1`)으로 올리고, 지원이 끝난 프런트엔드(`jQuery 1.12.4` · `bootstrap.js 3.3.7` · `html5shiv` · `respond` · `FontAwesome` 글꼴)를 정리한다.

- 작업 요청서: `notes/request.md`
- 검증 기준: `harness/CONTRACT.md`
- 범위: 유저 화면(`/`)과 외부 연동 API(`/api/v2/pages/`). 관리 화면(`/admin/`)은 범위에 넣지 않는다.
- 원본 태그: `legacy-start` / 테스트 고정 베이스라인 태그: `baseline-tests`

## 폴더

| 폴더 / 파일 | 역할 | 권한 규칙 |
|---|---|---|
| `notes/request.md` | 요청서 (유지할 기능 8건) | 고치지 않는다 |
| `notes/` (그 외) | 메모 (`problems.md`, `keep.md`, `analysis.md`, `review.md`) | 묻지 않고 쓴다 |
| `harness/CONTRACT.md` | 검증 기준 · 기준값 표 · 완료 조건 | 단계별로 채운다. 베이스라인 커밋 뒤 기대값은 고치지 않는다 |
| `bakerydemo/tests/` | 기능 중심 회귀/API/데이터 테스트 | 3단계(`feature-tests`)에서만 쓴다. `baseline-tests` 커밋 뒤에는 고치지 않는다 |
| `bakerydemo/` (앱 코드 · 템플릿 · 정적 파일), `requirements/` | 업그레이드·현대화 대상 코드 | 4단계(`fix-issue`)에서 승인된 범위만 고친다 |
| `.claude/` | 스킬 · 권한 설정 | 변경 시 사람이 확인한다 |
| `bakerydemodb` | 원본 데이터 DB | 업그레이드 전 반드시 백업(`bakerydemodb.bak-2022`)을 남긴다. 테스트는 별도 테스트 DB를 쓴다 |

## 실행 환경

가상환경을 활성화하지 않고 가상환경의 Python을 직접 부른다. 모든 명령은 `bakerydemo` 폴더에서 실행한다.

| 환경 | 용도 | Python 경로 (Windows PowerShell) |
|---|---|---|
| 원본 환경 (`.venv`) | 2022 원본 기준값 확인 · 베이스라인 테스트 통과 확인 | `.\.venv\Scripts\python.exe` |
| 목표 환경 (`.venv-next`) | Python 3.12 · Django 6 · Wagtail 8.1 업그레이드 및 검증 | `.\.venv-next\Scripts\python.exe` |
| 패키지 설치 (`uv`) | 키트 내부 캐시(`.tools/uv-cache`)와 Python 3.12 사용 | `py -3.12 ..\setup\kituv.py ...` |

- 원본 서버: `.\.venv\Scripts\python.exe manage.py runserver 8040`
- 목표 서버: `.\.venv-next\Scripts\python.exe manage.py runserver 8041`
- 전역 OS 설정(레지스트리 · PATH · 사용자 전역 pip/uv 캐시)은 바꾸지 않는다. 패키지 설치는 반드시 `..\setup\kituv.py`를 사용한다.
- 답과 보고는 한국어로 쓴다.

## 검사 명령

| 하는 일 | 명령 (Windows PowerShell) |
|---|---|
| 원본 Django 점검 | `.\.venv\Scripts\python.exe manage.py check` |
| 원본 테스트 실행 | `.\.venv\Scripts\python.exe manage.py test bakerydemo.tests` |
| 목표 Django 점검 | `.\.venv-next\Scripts\python.exe manage.py check` |
| 목표 테스트 실행 | `.\.venv-next\Scripts\python.exe manage.py test bakerydemo.tests` |
| 설치된 패키지 목록 확인 | `py -3.12 ..\setup\kituv.py pip list -p .venv-next` |
| 의존성 충돌 확인 | `py -3.12 ..\setup\kituv.py pip check -p .venv-next` |

- 검사 명령은 한 줄에 하나씩 실행한다.
- git 조회(`git status` · `diff` · `log` · `show` · `tag --list`)는 공유 설정(`.claude/settings.json`)으로 허용한다.

## 보고 형식

각 단계나 스킬이 일을 마치고 보고할 때 쓰는 공통 형식이다.

1. 결론 한 줄
2. 표 하나: `구분 | 항목 | 결과 | 근거(파일:줄 또는 명령 출력)`
3. 읽을 곳: 이번에 바꾼 기록 · 파일과 그 안의 절
4. 사람이 판단할 것: 확인·승인·선택이 필요한 사항 1~3줄

- 테스트 결과는 실행 출력에서 그대로 옮긴다.
- 직접 확인하지 못한 것은 「추측」이라고 쓴다.

## 공통 규칙

- **기능 먼저 고정**: 판을 올리기 전에 원본(2022) 실제 동작을 기준으로 기능 중심 테스트를 작성하고 원본 환경(`.venv`)에서 100% 통과시킨다.
- **테스트 불변**: `baseline-tests` 커밋 이후에는 테스트와 기대값을 고치지 않는다. (`upgrade-wagtail` 스킬이 테스트 수정을 권하더라도 이 규칙이 우선한다.) 만약 기대값이 정말 바뀌어야 하는 불가피한 사유가 생기면 임의로 고치지 말고 멈춘 뒤 사람에게 묻는다.
- **돌아갈 기준점**: 업그레이드 시작 전 테스트 커밋 + 태그(`baseline-tests`)와 DB 백업(`bakerydemodb.bak-2022`)을 반드시 남긴다.
- **한 번에 목표 판으로 시도, 막히면 문의**: `.venv-next`에 목표 판(`Wagtail 8.1 · Django 6 · Python 3.12`)을 한 번에 설치하고 테스트가 모두 통과할 때까지 고친다. 호환성·마이그레이션 등에서 막히거나 단계적 버전 경유 등 선택이 필요하면 임의 결정하지 말고 사람에게 역으로 문의한다.
- **커밋 및 태그**: 단계 완료 시마다 사람에게 확인받고 `git commit` · `git tag`를 실행한다. 요청·확인 없이 임의로 커밋하지 않는다.
- **오픈 소스 스킬 참고 주의**: `mattpocock` 스킬(`tdd`, `diagnosing-bugs`, `codebase-design`, `code-review`, `grilling`)이 가정하는 용어집 · 설계 결정 기록 · 이슈 트래커는 이 저장소에 없으므로 만들지 않고 건너뛴다.

## 이름 규칙

- 테스트 파일: `bakerydemo/tests/test_features.py` (유저 기능), `bakerydemo/tests/test_api.py` (외부 연동 API), `bakerydemo/tests/test_data.py` (DB 페이지·이미지 무결성), `bakerydemo/tests/test_frontend.py` (프런트엔드/모바일 `☰` 메뉴)
- 메모 파일: `notes/request.md` (요청서), `notes/problems.md` (현재 문제·취약점·버전 진단), `notes/keep.md` (유지 기능 체크리스트 및 원본 기준값), `notes/analysis.md` (업그레이드 호환성·영향 분석), `notes/review.md` (독립 리뷰 결과)
