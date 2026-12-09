# 완료 조건 전후 비교 보고 — bakerydemo (Wagtail 2.16 → 8.1 · Django 4.0 → 6.0 · Python 3.10 → 3.12)

- 참고 문서: `notes/request.md`, `notes/keep.md`, `tests/expected/baseline.json`, `tests/expected/api_pages.json`
- `notes/decisions.md`: **파일 없음** (`Test-Path 'notes\decisions.md'` → `False`). 단, 대화 중 승인하신 판단 1건(F5 검색 `q=bread`에서 Wagtail 2.16 버그 오매칭 항목 `"Bagel"` 제외 — 선택지 A)을 아래에 반영함.
- **종합 판정 (완료 조건 4건 기준)**:
  - **판 (C1)**: **충족** (`Python 3.12.16` · `Django 6.0.11` · `Wagtail 8.1` · `wagtailfontawesome` 제거)
  - **기능 중심 테스트 (C2 일부)**: **8/8 통과 (주의 1건: F5 기대값 1줄 변경)**
  - **화면 (C2 일부)**: **서버 응답/텍스트/링크 검증 통과 · 실제 브라우저 시각/모바일 `☰` 클릭은 미확인(직접 확인 필요)**
  - **데이터 (C3)**: **부분 충족 — 메모리 테스트 DB 통과, 단 실제 `bakerydemodb` 마이그레이션 미실행 (`migrate --check` exit 1)**
  - **커밋 (C4)**: **미충족 — 업그레이드 변경 32건 미커밋 + `bakerydemodb.before` 추적 외 파일 존재**

---

## 1. 판 (설치된 버전 전후 비교)

| 항목 | 원본 (2022 `.venv`) | 지금 (`.venv312`) | 달라진 점 (유저 화면 영향) | 실행 명령 · 출력 근거 |
|---|---|---|---|---|
| Python | `3.10.22` | **`3.12.16`** | 목표 판 충족 (유저 결과 동일) | `.\.venv312\Scripts\python.exe --version` → `Python 3.12.16` |
| Django | `4.0.10` | **`6.0.11`** | 목표 판 충족 (유저 결과 동일) | `.\.venv312\Scripts\python.exe -c "import importlib.metadata as m; ..."` → `Django==6.0.11` |
| Wagtail | `2.16.3` | **`8.1`** | 목표 판 충족 (검색 백엔드 `modelsearch` 전환으로 F5 1건 차이 발생) | 위 명령 출력 → `wagtail==8.1`, `modelsearch==1.3.2` |
| Pillow | `9.5.0` | **`13.0.0`** | 보안 취약 구버전 해소 (유저 결과 동일) | 위 명령 출력 → `Pillow==13.0.0` |
| 주요 의존성 | DRF `3.15.1`, modelcluster `5.3`, taggit `2.1.0`, debug-toolbar `3.8.1` | DRF `3.18.3`, modelcluster `6.5.1`, taggit `6.1.0`, debug-toolbar `6.3.0` | 호환 최신판 반영 (유저 결과 동일) | 위 명령 출력 |
| `wagtailfontawesome` | `1.1.4` | **제거됨** | **유저가 보는 아이콘 렌더링 방식 변경** (`fa-*` 글꼴 → 인라인 SVG) | `requirements/base.txt` 및 `bakerydemo/settings/base.py` 제거 확인 |
| Django 시스템 체크 | 0 issues | **0 issues** | 동일 | `.\.venv312\Scripts\python.exe manage.py check` → `System check identified no issues (0 silenced).` |

---

## 2. 기능 중심 테스트 전후 비교

| 항목 | 원본 (`baseline-tests` · `.venv`) | 지금 (`.venv312`) | 건너뜀 / 축소 여부 | 실행 명령 · 출력 근거 |
|---|---|---|---|---|
| 전체 테스트 수 | `8개` | **`8개`** | **줄어든 테스트 없음 (8 → 8)** | `.\.venv312\Scripts\python.exe manage.py test tests -v 2` → `Found 8 test(s).` / `Ran 8 tests in 3.205s` |
| 통과 / 실패 / 건너뜀 | 통과 8 · 실패 0 · 건너뜀 0 | **통과 8 · 실패 0 · 건너뜀 0** | **건너뛴 테스트 없음 (skipped=0)** | 출력 끝줄: `OK` (F1~F8 8개 모두 `... ok`) |
| `tests/test_features.py` 변경 | 기준본 (`86a11fc`) | **변경 없음 (0줄)** | 테스트 코드 무수정 | `git diff baseline-tests -- bakerydemo/tests/`에 `test_features.py` 미포함 |
| `tests/expected/api_pages.json` 변경 | 기준본 (`86a11fc`) | **변경 없음 (0줄)** | API 기대값 무수정 | `git diff baseline-tests -- bakerydemo/tests/`에 `api_pages.json` 미포함 |
| `tests/expected/baseline.json` 변경 | `f5_search.bread`: 6건 (`Bagel` 포함) | **`f5_search.bread`: 5건 (`Bagel` 제외)** | **달라짐 — 유저가 보는 결과 변화 있음** (대화에서 선택지 A 승인: Wagtail 2.16의 `Image(pk=39, "Rye Bread")` ↔ `BreadPage(pk=39, "Bagel")` PK 오매칭 버그가 Wagtail 8.1에서 수정됨) | `git diff baseline-tests -- bakerydemo/tests/` (`- "count": 6` / `+ "count": 5`, `- "Bagel"`) |

---

## 3. 화면 전후 비교 (`notes/keep.md` 줄마다 확인)

| 번호 | `notes/keep.md` 기능 | 원본 (2022 `.venv`) | 지금 (`.venv312`) | 달라진 점 · 유저 결과 변화 여부 | 근거 / 미확인 시 직접 볼 방법 |
|---|---|---|---|---|---|
| **F1-a** | 홈 · 상단 메뉴 6개 | `/` 200, 제목 `Welcome to the Wagtail Bakery!`, 메뉴 6개(`Breads`→`Locations`→`Blog`→`Gallery`→`Contact Us`→`About`) 모두 200 | **동일** (`test_f1_menu_and_mobile_toggle ... ok`) | 변화 없음 | `manage.py test tests -v 2` (`test_f1`: `ok`) |
| **F1-b** | 좁은 화면 `☰` 모바일 메뉴 열림 · 드롭다운 | `jquery-1.12.4.min.js` + `bootstrap.min.js`로 `#main-navigation` 토글 | 레거시 JS 4개 삭제 → `static/js/navigation.js`(바닐라 JS)로 교체. 버튼/내비 HTML 존재는 확인, **실제 브라우저 클릭 동작은 미확인** | **구현 교체 (유저 결과 동일 의도 — 미확인)** | **직접 볼 방법**: 실제 DB 마이그레이션 후 `.\.venv312\Scripts\python.exe manage.py runserver 8041` 실행 → 브라우저에서 `http://127.0.0.1:8041/` 열고 개발자 도구(F12) 모바일 뷰(`375px`)로 좁힌 뒤 `☰` 버튼 클릭 시 메뉴 열림/닫힘과 콘솔 오류 0건 확인 |
| **F1-c** | 브레드크럼(홈) · 푸터(3개) 아이콘 | `wagtailfontawesome` 글꼴 아이콘 (`fa-home`, `fa-github`, `fa-twitter`, `fa-link`) | **인라인 SVG로 대체** (`breadcrumbs.html`, `footer.html`) — **실제 시각 비교는 미확인** | **달라짐 — 유저가 보는 아이콘 그래픽 미세 차이 가능 (미확인)** | **직접 볼 방법**: 원본 서버(`8040`)와 새 서버(`8041`)에서 `/breads/`(브레드크럼) 및 페이지 하단 푸터 아이콘 3개를 나란히 비교하고 Network 탭에 `font-awesome` 요청이 0건인지 확인 |
| **F2** | 블로그 글 순서(6편) · 태그 필터(`/blog/tags/baking/`) | `-date_published` 6편 순서 고정, 태그 8개 링크, `/blog/tags/baking/` 1건(`The Greatest Thing Since Sliced Bread`) | **동일** (`test_f2_blog_order_and_tag_filter ... ok`) | 변화 없음 | `manage.py test tests -v 2` (`test_f2`: `ok`) |
| **F3** | 빵 11개 · 원산지(`origin`) 및 종류(`bread_type`) | 11개, `Anadama`/`Anpan`/`Bagel` 원산지·종류 표시 | **동일** (`test_f3_breads_origin_and_type ... ok`) | 변화 없음 | `manage.py test tests -v 2` (`test_f3`: `ok`) |
| **F4** | 매장 6곳 · 7일 영업시간 · 영업 상태 문구 | 6곳, 7일 영업시간, 월 10:00 열림 / 월 22:00 닫힘 / 화 10:00 닫힘(원본 버그 유지) | **동일** (`test_f4_locations_hours_and_open_status ... ok`) | 변화 없음 (원본 화요일 버그도 그대로 유지) | `manage.py test tests -v 2` (`test_f4`: `ok`) |
| **F5** | 검색 (`/search/?q=...`) | `bread` 6건(`Bagel` 포함), `Reykjavik` 1건, `chocolate` 7건, `sourdough` 1건 | `bread` **5건(`Bagel` 제외)**, `Reykjavik` 1건, `chocolate` 7건, `sourdough` 1건 (`test_f5 ... ok`) | **달라짐 — 유저가 보는 `q=bread` 검색 결과에서 `Bagel` 1건 제외** (Wagtail 2.16 오매칭 버그 해소, 선택지 A 승인) | `manage.py test tests -v 2` (`test_f5`: `ok`), `git diff baseline-tests -- bakerydemo/tests/` |
| **F6** | 문의 (`/contact-us/` 제출 → 감사 화면) | 필수 5필드 제출 → `Thanks!` / `We've received your message and will get back to you shortly.` | **동일** (`test_f6_contact_form_submission_shows_thank_you ... ok`) | 변화 없음 | `manage.py test tests -v 2` (`test_f6`: `ok`) |
| **F7** | 외부 연동 API (`/api/v2/pages/`) | `meta.total_count=30`, 최상위 키 `items,meta`, 항목 20건 키·값 전체 일치 | **동일** (`test_f7_api_v2_pages_schema_and_values ... ok`) | 변화 없음 (`api_pages.json` 100% 일치) | `manage.py test tests -v 2` (`test_f7`: `ok`) |

---

## 4. 데이터 전후 비교 (`bakerydemodb`)

| 항목 | 원본 (2022 `bakerydemodb`) | 지금 (`bakerydemodb` 실측) | 상태 · 유저 영향 | 실행 명령 · 출력 근거 |
|---|---|---|---|---|
| 테스트 DB 데이터 (F8) | `Page` 31 (live 31) · `Image` 37 · 유형별 건수 일치 | **동일** (`test_f8_db_pages_and_images_preserved ... ok`) | 통과 (단, `bakerydemo.json` 픽스처 기준 메모리 DB) | `manage.py test tests -v 2` (`test_f8`: `ok`) |
| 실제 `bakerydemodb` 행 수 | `wagtailcore_page` 31 (live 31) · `wagtailimages_image` 37 | **`wagtailcore_page` 31 (live 31) · `wagtailimages_image` 37** | 데이터 수 동일 (아직 미변경) | `sqlite3` 읽기 전용 조회 → `wagtailcore_page: 31 live: 31 wagtailimages_image: 37` |
| 실제 `bakerydemodb` 스키마 마이그레이션 상태 | 2022 (Wagtail 2.16) 스키마 | **미적용 (아직 올리지 않음)** | **미완료 — `.venv312` 서버를 실제 `bakerydemodb`로 띄우려면 마이그레이션 + `update_index` 필요** | `.\.venv312\Scripts\python.exe manage.py migrate --check` → `migrate_check_exit=1` |

- **직접 확인 방법**: 실제 `bakerydemodb` 백업 후 `.\.venv312\Scripts\python.exe manage.py migrate` 및 `update_index` 실행 → 다시 `migrate --check`(exit 0)와 `Page 31 / Image 37` 건수, `http://127.0.0.1:8041/api/v2/pages/` 응답을 직접 확인.

---

## 5. 커밋 전후 비교 (`git log` · `git tag` · `git status`)

| 항목 | 완료 기준 (C4) | 지금 상태 | 판정 | 실행 명령 · 출력 근거 |
|---|---|---|---|---|
| 기준점 태그 | `legacy-start` 및 테스트 기준점 태그 존재 | `legacy-start` (`2e4a6dd`), `contract` (`ffbc318`), `baseline-tests` (`86a11fc`) 존재 | **충족** | `git tag --list` → `baseline-tests`, `contract`, `legacy-start` |
| 업그레이드 결과 커밋 | 올린 결과가 커밋되어 있음 | **아직 미커밋** (`HEAD`가 `baseline-tests`인 `86a11fc`에 머물러 있음) | **미충족 (커밋 대기)** | `git log --oneline --decorate -n 5` → `86a11fc (HEAD -> main, tag: baseline-tests)` |
| Working tree 정리 | 남은 변경 없음 (`git status` clean) | 수정 27건 · 삭제 4건 · 신규 1건(`navigation.js`) + 추적 외 `?? bakerydemodb.before` 존재 | **미충족** | `git status -sb` |
| 부가 확인 (`CLAUDE.md`) | 새 가상환경 경로(`.venv312`) 반영 | `CLAUDE.md`에 아직 `.venv-next`로 기재되어 있음 | **참고 (원하면 갱신 필요)** | `CLAUDE.md` 「실행 환경」 · 「검사 명령」 |
