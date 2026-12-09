# 검증 기준 (CONTRACT) — bakerydemo 레거시 현대화

- 요청서: `notes/request.md`
- 범위: 유저 화면(`/`) 및 외부 연동 API(`/api/v2/pages/`). 관리 화면(`/admin/`) 제외.
- 베이스라인 태그: `baseline-tests` (3단계 테스트 완료 커밋 — 이후 테스트·기대값 변경 금지)

## 1. 완료 조건 (4개 모두 참이면 완료)

| # | 완료 조건 | 확인 방법 | 원본 상태 (2022) | 목표 상태 (현행) | 판정 |
|---|---|---|---|---|---|
| C1 | Wagtail 8.1 · Django 6 · Python 3.12로 돈다 | 설치된 판 목록 (`kituv.py pip list -p .venv-next`) | Python 3.10.22 / Django 4.0.10 / Wagtail 2.16.3 | Python 3.12.x / Django 6.x / Wagtail 8.1.x | 대기 |
| C2 | 유저가 쓰는 기능이 그대로다 | 기능 중심 테스트 전체 통과 + 화면(데스크톱·모바일 `☰`) 비교 | 테스트 0개 (2단계에서 기준값 확보) | 전체 통과 + 레거시 JS/FontAwesome 정리 후 화면 동일 | 대기 |
| C3 | 외부 연동 API 응답과 DB 데이터가 그대로다 | API 테스트 + DB 페이지/이미지 수 대조 | 2단계에서 실제 수치 기록 | 원본과 100% 일치 | 대기 |
| C4 | 기준점과 올린 결과가 커밋되어 있다 | `git log` · `git status` · `git tag --list` | `legacy-start` | `baseline-tests` + 최종 커밋 (working tree clean) | 대기 |

## 2. 유지할 기능 (8건) 및 테스트 매핑

| 번호 | 기능 | 요청서 기대 동작 | 원본 기준값 (2단계에서 채움) | 실행하는 테스트 (3단계에서 채움) |
|---|---|---|---|---|
| F1 | 메뉴 | 홈과 위 메뉴로 모든 화면 이동, 좁은 화면에서 `☰` 단추로 메뉴 열림 | 홈 `/` + 상단 메뉴 6개(`Breads`, `Locations`, `Blog`, `Gallery`, `Contact Us`, `About`) + 모바일 토글 버튼(`#main-navigation`) | _(3단계 기록)_ |
| F2 | 블로그 | 글 목록 순서 유지, 태그 클릭 시 해당 태그 글만 남음 | 6편 고정 순서(`Tracking Wild Yeast`→…→`Desserts with Benefits`), `/blog/tags/baking/` 1건(`The Greatest Thing Since Sliced Bread`) | _(3단계 기록)_ |
| F3 | 빵 | 빵마다 원산지와 종류 표시 | 11개 빵 (예: `Anadama` — `United States (New England)` / `Yeast bread`, `Anpan` — `Japan` / `Sweet bun`) | _(3단계 기록)_ |
| F4 | 매장 | 영업시간과 영업 상태 문구 표시 | 6개 매장 (`Akranes`, `Hof`, `Höfn`, `Reykjavik`, `Selfoss`, `Vik`), 각 7일 영업시간 + 영업 상태 문구 | _(3단계 기록)_ |
| F5 | 검색 | 검색 시 맞는 글 · 빵 · 매장 출력 | `q=bread`(6건), `q=Reykjavik`(1건), `q=chocolate`(7건), `q=sourdough`(1건) | _(3단계 기록)_ |
| F6 | 문의 | 문의 제출 시 감사 화면 표시 | `/contact-us/` 5개 필수 필드 제출 → `Thanks!` / `We've received your message and will get back to you shortly.` | _(3단계 기록)_ |
| F7 | 외부 연동 API | `/api/v2/pages/` 응답의 항목 이름과 값 유지 | `meta.total_count=30`, 최상위 키 `items,meta`, 항목 키 `id,meta,title`, `meta` 키 6개, 첫 항목 `id=60` `base.HomePage` | _(3단계 기록)_ |
| F8 | 데이터 | DB의 페이지와 이미지가 그대로 유지 | `Page` 31건(live 31), `Image` 37건 (`BreadPage` 11, `BlogPage` 6, `LocationPage` 6 등) | _(3단계 기록)_ |

## 3. 프런트엔드 정리 목표

| 항목 | 원본 (2022) | 목표 (현행) | 비고 |
|---|---|---|---|
| jQuery | `jquery-1.12.4.min.js` | 제거 | 지원 종료 JS |
| Bootstrap JS | `bootstrap.min.js` (3.3.7) | 제거 | 모바일 `☰` 메뉴 토글은 바닐라 JS로 대체 |
| IE8 폴리필 | `html5shiv.min.js`, `respond.min.js` | 제거 | 레거시 IE8 전용 |
| 아이콘 | `FontAwesome` 글꼴 (`wagtailfontawesome` 포함) | 인라인 SVG 등으로 대체 | 화면 시각 결과 유지 |

## 4. 원본 DB · API 기준값 스냅샷 (2022 `.venv` 실측 완료)

- **전체 Page 수**: `31` (live: `31`)
- **전체 Image 수**: `37`
- **주요 페이지별 건수**: `HomePage` 1, `BreadsIndexPage` 1, `BreadPage` 11, `LocationsIndexPage` 1, `LocationPage` 6, `BlogIndexPage` 1, `BlogPage` 6, `GalleryPage` 1, `FormPage` 1, `StandardPage` 1
- **`/api/v2/pages/`**: `meta.total_count = 30`, 최상위 키 `["items", "meta"]`, 항목 키 `["id", "meta", "title"]`, `meta` 키 `["detail_url", "first_published_at", "html_url", "locale", "slug", "type"]`
