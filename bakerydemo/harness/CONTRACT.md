# bakerydemo 레거시 현대화 검증 기준 — 목표 · 유지할 기능 · 완료 기준 · 변경 범위

- 검증 기준 = 판을 올리기 전후에 바뀌면 안 되는 기능(회귀 테스트)과 완료 조건, 변경 허용 범위를 고정한 기준 문서다.
- 작업 요청서: `notes/request.md` · 원본 기준값 체크리스트: `notes/keep.md` · 문제 기록 초안: `notes/problems.md`
- 테스트가 「맞다」고 볼 값은 **2022 원본 사이트(`.venv`)가 실제로 낸 결과**다. 베이스라인 커밋(`baseline-tests` 태그) 뒤에는 테스트와 기대값을 고치지 않는다.
- 표의 번호(`F1`~`F8`, `C1`~`C4`)는 「기능 한 줄 → 테스트(`test_f1_…`) → 검사 출력」을 잇는 고리다.

| 이 문서의 절 | 채우는 때 | 채우는 사람 |
|---|---|---|
| 목표 · 변경 범위 · 원본 기준값 | 2단계 분석 완료 | Claude (내가 읽고 승인) |
| 유지할 기능 표의 테스트 매핑 · 비교표 | 3단계 기능 중심 테스트 | Claude (쓰기 확인 창에서 확인 후 `baseline-tests` 커밋) |
| 완료 기준 판정 | 5단계 최종 검증 | Claude (출력 근거 첨부, 내가 최종 확인) |

---

## 1. 목표

| 항목 | 현재 (2022 원본 `.venv`) | 목표 (현행 `.venv-next`) | 범위 메모 |
|---|---|---|---|
| Python | `3.10.22` | `3.12.x` | `.tools/python` + `../setup/kituv.py` 사용 |
| Django | `4.0.10` | `6.x` | 로컬 개발 환경(`settings.dev`) 기준 |
| Wagtail | `2.16.3` | `8.1.x` | 유저 화면(`/`) · 외부 API(`/api/v2/pages/`)만 대상, `/admin/` 제외 |
| 프런트엔드 | `jQuery 1.12.4`, `bootstrap.js 3.3.7`, `html5shiv`, `respond`, `FontAwesome` 글꼴 | 레거시 JS/IE8 폴리필/`wagtailfontawesome` 제거, 모바일 `☰` 바닐라 JS + 아이콘 대체 | 화면과 동작은 원본과 동일 유지 |

---

## 2. 유지할 기능 (회귀 테스트: 올리기 전후 모두 통과)

테스트 데이터 · 실행 테스트 칸은 3단계(`feature-tests`)에서 채운다.

| 번호 | 유지할 기능 (사람이 읽는 이름) | 2022 원본 실측 기준값 (`notes/keep.md`) | 실행하는 테스트 |
|---|---|---|---|
| F1 | 메뉴: 홈과 위 메뉴로 모든 화면에 가고, 좁은 화면에서는 `☰` 단추로 메뉴가 열린다 | 홈 `/` 200(`Welcome to the Wagtail Bakery!`), 상단 메뉴 6개(`Breads`, `Locations`, `Blog`, `Gallery`, `Contact Us`, `About`), 모바일 `☰` 토글(`#main-navigation`) | _(3단계 기록)_ |
| F2 | 블로그: 글 목록 순서가 그대로이고, 태그를 누르면 그 태그의 글만 남는다 | `/blog/` 6편 `-date_published` 순서 유지, `/blog/tags/baking/` → `The Greatest Thing Since Sliced Bread` 1건만 표시 | _(3단계 기록)_ |
| F3 | 빵: 빵마다 원산지와 종류가 보인다 | `/breads/` 11개 빵, 예: `Anadama`(`United States (New England)` / `Yeast bread`), `Anpan`(`Japan` / `Sweet bun`), `Bagel`(`Polish/Ashkenazi Jewish` / `Yeast bread`) | _(3단계 기록)_ |
| F4 | 매장: 영업시간과 영업 상태 문구가 보인다 | `/locations/` 6개 매장(`Akranes`, `Hof`, `Höfn`, `Reykjavik`, `Selfoss`, `Vik`), 각 7일 영업시간 + 영업 상태 문구 | _(3단계 기록)_ |
| F5 | 검색: 검색하면 맞는 글 · 빵 · 매장이 나온다 | `/search/?q=bread`(6건), `q=Reykjavik`(1건), `q=chocolate`(7건), `q=sourdough`(1건) | _(3단계 기록)_ |
| F6 | 문의: 문의를 보내면 감사 화면이 뜬다 | `/contact-us/` 필수 5필드(`subject`, `your_name`, `your_email`, `purpose`, `body`) POST → `Thanks!` / `We've received your message and will get back to you shortly.` | _(3단계 기록)_ |
| F7 | 외부 연동 API: `/api/v2/pages/` 응답의 항목 이름과 값이 그대로다 | `meta.total_count=30`, 최상위 키 `["items", "meta"]`, 항목 키 `["id", "meta", "title"]`, `meta` 키 6개(`detail_url`, `first_published_at`, `html_url`, `locale`, `slug`, `type`), 첫 항목 `id=60` `base.HomePage` | _(3단계 기록)_ |
| F8 | 데이터: DB의 페이지와 이미지가 그대로다 | `bakerydemodb` 전체 `Page` 31건(live 31), `Image` 37건 (`BreadPage` 11, `BlogPage` 6, `LocationPage` 6 등) | _(3단계 기록)_ |

---

## 3. 완료 기준 (아래 넷이 모두 참이면 끝)

| 번호 | 완료 조건 | 무엇으로 확인하나 | 판정 |
|---|---|---|---|
| C1 | `Wagtail 8.1 · Django 6 · Python 3.12`로 돈다 | `.\.venv-next\Scripts\python.exe --version`, `py -3.12 ..\setup\kituv.py pip list -p .venv-next`, `pip check`, `manage.py check` | 대기 |
| C2 | 유저가 쓰는 기능이 그대로다 | `.\.venv-next\Scripts\python.exe manage.py test bakerydemo.tests` 전체 통과 + 레거시 JS/FontAwesome 제거 확인 + 원본(`8040`) 대비 화면(데스크톱·모바일 `☰`) 비교 | 대기 |
| C3 | 외부 연동 API 응답과 DB 데이터가 그대로다 | API 테스트 통과 + 마이그레이션된 실제 `bakerydemodb`의 `Page` 31건 · `Image` 37건 수 확인 | 대기 |
| C4 | 기준점과 올린 결과가 커밋되어 있다 | `git log` (`legacy-start` → `baseline-tests` → 최종 커밋), `git status` clean, `git diff baseline-tests -- bakerydemo/tests/ notes/request.md` 변경 없음 | 대기 |

---

## 4. 변경 범위 (고칠 파일과 고치지 않을 파일)

### 고칠 파일 (4단계 업그레이드 · 프런트엔드 정리 대상)
- 의존성: `requirements/base.txt`
- 설정 · 라우팅: `bakerydemo/settings/base.py` · `bakerydemo/settings/dev.py` · `bakerydemo/urls.py`
- 앱 코드: `bakerydemo/base/blocks.py` · `bakerydemo/base/models.py` · `bakerydemo/base/wagtail_hooks.py` · `bakerydemo/base/templatetags/navigation_tags.py` · `bakerydemo/base/management/commands/load_initial_data.py` · `bakerydemo/blog/models.py` · `bakerydemo/breads/models.py` · `bakerydemo/locations/models.py` · `bakerydemo/search/views.py`
- 마이그레이션: `bakerydemo/base/migrations/*.py` · `bakerydemo/blog/migrations/*.py` · `bakerydemo/breads/migrations/*.py` · `bakerydemo/locations/migrations/*.py` (및 필요 시 신규 마이그레이션)
- 템플릿 · 정적 파일: `bakerydemo/templates/base.html` · `bakerydemo/templates/includes/head.html` · `bakerydemo/templates/includes/header.html` · `bakerydemo/templates/includes/footer.html` · `bakerydemo/templates/tags/breadcrumbs.html` · `bakerydemo/templates/tags/top_menu.html` · `bakerydemo/static/js/` (레거시 JS 제거 및 바닐라 JS 추가)

### 고치지 않을 파일
- **요청서 · 기준값**: `notes/request.md` · `notes/keep.md`
- **테스트 · 검증 기준 (`baseline-tests` 커밋 이후)**: `bakerydemo/tests/**` · `harness/CONTRACT.md`(완료 판정 칸 제외)
- **원본 환경 · 원본 백업**: `.venv/` · `bakerydemodb.bak-2022` · `../setup/` · `../.tools/`
- **범위 밖 운영 설정**: `requirements/production.txt` · `bakerydemo/settings/production.py` · `Dockerfile` · `docker-compose.yml` · `Vagrantfile` (실행을 막지 않는 한 미수정)

---

## 5. 비교표 — 원본 기준값과 테스트 실행 값 (3단계에서 채움)

| 번호 | 2022 원본 기준값 | `.venv` 테스트 결과 | `.venv-next` 테스트 결과 | 같나 |
|---|---|---|---|---|
| F1~F8 | `notes/keep.md` 기준 | _(3단계 기록)_ | _(4단계 기록)_ | 대기 |

---

## 6. 테스트 작성 규칙 및 하지 말 것

- 테스트 파일은 `bakerydemo/tests/` 아래에 `test_features.py`, `test_api.py`, `test_data.py`, `test_frontend.py`로 두고, 테스트 메서드 이름은 번호로 시작한다(`test_f1_…` ~ `test_f8_…`).
- 각 테스트 바로 위 주석 한 줄에 지키는 기능 이름을 적는다.
- **하지 말 것**: `baseline-tests` 태그 이후 테스트·기대값 수정, 원본 `.venv` 변경, 백업 없는 `bakerydemodb` 변경, 확인 없는 `git commit` · `git tag` · `git push`.
