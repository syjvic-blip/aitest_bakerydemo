# 지킬 기능 체크리스트 및 원본 기준값 (2022 `.venv` 실측)

아래 값은 모두 2022 원본 환경(`Python 3.10.22 / Django 4.0.10 / Wagtail 2.16.3`, `bakerydemodb`)에서 읽기 전용으로 실측한 결과다.

## F1. 메뉴 (홈 · 상단 메뉴 · 모바일 ☰ 메뉴)
- 홈 URL `/` → HTTP `200`, 제목 `Welcome to the Wagtail Bakery!`
- 상단 메뉴 6개 (순서 유지):
  1. `Breads` (`/breads/`)
  2. `Locations` (`/locations/`)
  3. `Blog` (`/blog/`)
  4. `Gallery` (`/gallery/`)
  5. `Contact Us` (`/contact-us/`)
  6. `About` (`/about/`)
- 좁은 화면(모바일) 메뉴: `button.navbar-toggle[aria-label="Mobile menu"]` 클릭 시 `#main-navigation`이 열리고 `aria-expanded`가 토글됨.

## F2. 블로그 (`/blog/`)
- 목록 URL `/blog/` → HTTP `200`, 포스트 6건, 표시 순서 고정:
  1. `Tracking Wild Yeast` (2019-01-12)
  2. `Bread and Circuses` (2019-02-14)
  3. `The Great Icelandic Baking Show` (2019-03-21)
  4. `The Joy of (Baking) Soda` (2019-02-08)
  5. `The Greatest Thing Since Sliced Bread` (2019-02-02)
  6. `Desserts with Benefits` (2019-02-24)
- 전체 태그 8개: `baking`, `dessert`, `fermentation`, `fire`, `grain`, `sandwich`, `soda`, `yeast`
- 태그 필터 `/blog/tags/baking/` → HTTP `200`, `The Greatest Thing Since Sliced Bread` 1건만 표시 (다른 글 미노출)

## F3. 빵 (`/breads/`)
- 목록 URL `/breads/` → HTTP `200`, 총 11개 빵
- 빵마다 원산지(`origin`)와 종류(`bread_type`) 표시:
  - `Anadama` (`/breads/anadama-bread/`) → 원산지 `United States (New England)`, 종류 `Yeast bread`
  - `Anpan` (`/breads/anpan/`) → 원산지 `Japan`, 종류 `Sweet bun`
  - `Bagel` (`/breads/bagel/`) → 원산지 `Polish/Ashkenazi Jewish`, 종류 `Yeast bread`

## F4. 매장 (`/locations/`)
- 목록 URL `/locations/` → HTTP `200`, 총 6개 매장 (`Akranes`, `Hof`, `Höfn`, `Reykjavik`, `Selfoss`, `Vik`)
- 각 매장 상세(예: `/locations/reykjavik/`, `/locations/akranes/`) → HTTP `200`, 요일별 영업시간 7건과 현재 영업 상태 문구(`Open now` 또는 `Closed`) 표시

## F5. 검색 (`/search/?q=...`)
- `/search/?q=bread` → HTTP `200`, 6건 (`Bagel`, `Black bread`, `Bread and Circuses`, `The Great Icelandic Baking Show`, `The Joy of (Baking) Soda`, `The Greatest Thing Since Sliced Bread`) — 빵 + 블로그
- `/search/?q=Reykjavik` → HTTP `200`, 1건 (`Reykjavik`) — 매장
- `/search/?q=chocolate` → HTTP `200`, 7건 (매장 6곳 + `Desserts with Benefits`) — 매장 + 블로그
- `/search/?q=sourdough` → HTTP `200`, 1건 (`The Greatest Thing Since Sliced Bread`)

## F6. 문의 (`/contact-us/`)
- GET `/contact-us/` → HTTP `200`, 제목 `Contact Us`
- 필수 입력 필드 5개: `subject`, `your_name`, `your_email`, `purpose` (dropdown), `body`
- 유효한 POST 제출 → 감사 화면(landing page) 반환, 본문에 `Thanks!` 및 `We've received your message and will get back to you shortly.` 포함

## F7. 외부 연동 API (`/api/v2/pages/`)
- GET `/api/v2/pages/` → HTTP `200`, JSON 응답
- 최상위 키: `["items", "meta"]`
- `meta.total_count`: `30` (기본 응답 `items` 20건)
- 각 item 키: `["id", "meta", "title"]`
- 각 item의 `meta` 키: `["detail_url", "first_published_at", "html_url", "locale", "slug", "type"]`
- 첫 항목 샘플: `id=60`, `title="Welcome to the Wagtail Bakery!"`, `meta.type="base.HomePage"`, `meta.slug="home"`, `meta.locale="en"`, `meta.first_published_at="2019-02-10T16:24:31.388000Z"`

## F8. 데이터 (`bakerydemodb`)
- 전체 `Page` 수: `31` (live: `31`)
- 전체 `Image` 수: `37`
- 유형별 페이지 수: `HomePage` 1, `BreadsIndexPage` 1, `BreadPage` 11, `LocationsIndexPage` 1, `LocationPage` 6, `BlogIndexPage` 1, `BlogPage` 6, `GalleryPage` 1, `FormPage` 1, `StandardPage` 1
