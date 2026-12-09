# 문제 기록 초안 — bakerydemo 현행화 (Wagtail 8.1 · Django 6 · Python 3.12)

> 참고 문서: `notes/request.md` · `notes/gap.md` · `notes/keep.md`
> 이 문서는 초안이다. 올리기를 막는 항목과 체크리스트(F1~F8) 기능을 깨뜨릴 수 있는 항목만 문제로 올렸으며, 최종 채택 여부는 사람이 고른다.

---

## 얽힘 관계 요약 (함께 풀어야 하는 문제)

- **P1 ↔ P2 ↔ P3 (핵심 업그레이드 묶음)**: 패키지 의존성 사슬(P1) 때문에 Python 3.12 · Django 6 · Wagtail 8.1을 한 번에 설치해야 하며, 설치 직후 `wagtail.core`·구 Panel·`modeladmin` 제거(P2)와 기존 마이그레이션의 `wagtail.core` 참조 및 `StreamField` 전환(P3)을 함께 고치지 않으면 서버 부팅과 `migrate` 자체가 되지 않는다.
- **P1 ↔ P5 (`wagtailfontawesome` 제거 연동)**: P1에서 `wagtailfontawesome` 패키지를 제거하면 `head.html`의 `{% fontawesome_css %}`가 즉시 500 오류를 내므로 P5의 템플릿·아이콘 대체와 함께 처리해야 한다.
- **P1~P4 → P6 (기능·API 회귀 검증)**: P6(F2·F3·F4·F6·F7)은 P1~P4 업그레이드 이후에 발생할 수 있는 회귀 위험이므로, 업그레이드 전 기능 중심 테스트로 먼저 고정한 뒤 P1~P4 완료 시점에 일괄 검증한다.

---

## 올린 문제 목록

### P1. 패키지 의존성 사슬 및 목표 판 설치 차단
- **함께 풀어야 하는 문제**: P2, P3, P5
- **관련 기능**: 전체 (F1~F8)
- **근거**:
  - `requirements/base.txt:1-5` (`Django>=4.0,<4.1`, `wagtail>=2.16,<2.17`, `wagtailfontawesome>=1.1.3,<1.2`, `django-debug-toolbar>=3.2,<4`)
  - `.venv` 메타데이터: `wagtail==2.16.3`이 `Django (>=3.2,<4.1)`, `Pillow (>=4.0.0,<10.0.0)`, `django-modelcluster (<6.0)`, `django-taggit (<3.0)`, `django-treebeard (<5.0)`, `Willow (<1.5)`로 묶음
  - `.venv` 실행 경고: `wagtailfontawesome/wagtail_hooks.py:2` (`pkg_resources` deprecation)
  - 공식 지원 표: Wagtail 8.1은 Django `5.2, 6.0, 6.1` · Python `3.11~3.15`, Django 6.0은 Python `3.12~3.14`만 지원
- **완료 상태**:
  - 새 가상환경(`.venv-next`)에 Python `3.12.x`, Django `6.x`, Wagtail `8.1.x`가 충돌 없이 설치되어 있고, `wagtailfontawesome`이 제거되어 있다.
- **내가 직접 해 볼 확인 방법**:
  1. `.\.venv-next\Scripts\python.exe --version` → `Python 3.12.x` 확인
  2. `py -3.12 ..\setup\kituv.py pip list -p .venv-next` → `Django 6.x`, `wagtail 8.1.x` 설치 및 `wagtailfontawesome` 미포함 확인
  3. `py -3.12 ..\setup\kituv.py pip check -p .venv-next` → 의존성 충돌 없음 확인

### P2. Wagtail 5/6+ 제거 API(`wagtail.core`, 구 Panel, `modeladmin`) 및 Django 5/6 제거 설정으로 인한 부팅 차단
- **함께 풀어야 하는 문제**: P1, P3
- **관련 기능**: 전체 (F1~F8)
- **근거**:
  - `wagtail.core` 제거: `bakerydemo/settings/base.py:60`, `bakerydemo/urls.py:9`, `bakerydemo/base/blocks.py:3`, `bakerydemo/base/models.py:16-17`, `bakerydemo/blog/models.py:14-15`, `bakerydemo/breads/models.py:10-11`, `bakerydemo/locations/models.py:9-11`, `bakerydemo/search/views.py:5`, `bakerydemo/base/templatetags/navigation_tags.py:3`
  - `wagtail.admin.edit_handlers` / 구 Panel 제거: `bakerydemo/base/models.py:8-19`, `bakerydemo/blog/models.py:13-18`, `bakerydemo/breads/models.py:7-14`, `bakerydemo/locations/models.py:10-13`
  - `wagtail.contrib.modeladmin` 제거: `bakerydemo/settings/base.py:57`, `bakerydemo/base/wagtail_hooks.py:1-2` (Wagtail 6.0 릴리스 노트)
  - 제거/변경된 설정: `bakerydemo/settings/base.py:152` (`USE_L10N`), `bakerydemo/settings/dev.py:8` (`BASE_URL` → `WAGTAILADMIN_BASE_URL`)
- **완료 상태**:
  - 목표 환경(`.venv-next`)에서 `ImportError` / `ModuleNotFoundError` / 시스템 체크 오류 없이 Django 앱이 정상 부팅된다.
- **내가 직접 해 볼 확인 방법**:
  1. `.\.venv-next\Scripts\python.exe manage.py check` → `System check identified no issues (0 silenced).` 확인
  2. `.\.venv-next\Scripts\python.exe manage.py runserver 8041` 실행 후 `http://127.0.0.1:8041/` 접속 시 200 OK 확인

### P3. 기존 마이그레이션의 `wagtail.core` 참조 및 `bakerydemodb` 데이터(`StreamField` · 누적 마이그레이션) 손상 위험
- **함께 풀어야 하는 문제**: P1, P2
- **관련 기능**: **F8 (데이터: DB 페이지 31건 · 이미지 37건)**
- **근거**:
  - 기존 마이그레이션 import 차단: `bakerydemo/base/migrations/0001_initial.py:8-9`, `bakerydemo/locations/migrations/0003_auto_20170329_0055.py:6-7` 등 4개 앱 마이그레이션 다수
  - `StreamField` JSON 전환 및 누적 마이그레이션 위험(추측): `bakerydemo/base/models.py:124-350`, `bakerydemo/blog/models.py:70`, `bakerydemo/breads/models.py:101`, `bakerydemo/locations/models.py:142`, Wagtail 6.0 릴리스 노트
- **완료 상태**:
  - `bakerydemodb` 사본(백업 `bakerydemodb.bak-2022` 보존)에 대해 목표 환경(`.venv-next`)에서 `migrate`가 오류 없이 끝나고, 전체 `Page` 31건(live 31) · `Image` 37건 및 본문 `StreamField` 내용이 원본과 동일하게 조회된다.
- **내가 직접 해 볼 확인 방법**:
  1. `.\.venv-next\Scripts\python.exe manage.py migrate --check` → 미적용 마이그레이션 없음 확인
  2. `.\.venv-next\Scripts\python.exe manage.py test bakerydemo.tests`의 DB 데이터 테스트 통과 및 페이지 31건·이미지 37건 수 직접 확인

### P4. 검색 뷰의 `Query` 모델 경로 변경으로 인한 검색 오류
- **함께 풀어야 하는 문제**: P1, P2
- **관련 기능**: **F5 (검색: 글 · 빵 · 매장 검색 결과)**
- **근거**:
  - `bakerydemo/search/views.py:6` (`from wagtail.search.models import Query`), `bakerydemo/search/views.py:38-41` (`Query.get(search_query).add_hit()`) — Wagtail 6.0+에서 `wagtail.contrib.search_promotions.models`로 이동
- **완료 상태**:
  - `/search/?q=...` 요청 시 500 오류 없이 블로그 글·빵·매장 검색 결과가 원본 기준값(`q=bread` 6건, `q=Reykjavik` 1건, `q=chocolate` 7건, `q=sourdough` 1건)과 동일하게 출력된다.
- **내가 직접 해 볼 확인 방법**:
  1. 브라우저에서 `http://127.0.0.1:8041/search/?q=bread`, `?q=Reykjavik`, `?q=chocolate` 검색 시 원본(`8040`)과 동일한 결과 목록 확인
  2. 기능 테스트 중 검색 테스트 통과 확인

### P5. 레거시 프런트엔드(`jQuery`·`bootstrap.js`·IE8 폴리필) 및 `wagtailfontawesome` 제거 시 메뉴·아이콘 깨짐
- **함께 풀어야 하는 문제**: P1 (`wagtailfontawesome` 패키지 제거와 직결)
- **관련 기능**: **F1 (메뉴: 상단 메뉴 · 좁은 화면 `☰` 메뉴)**, 브레드크럼·푸터 아이콘
- **근거**:
  - `bakerydemo/templates/includes/head.html:30-31` (`{% load wagtailfontawesome %}{% fontawesome_css %}`), `46-47` (`html5shiv.min.js`, `respond.min.js`)
  - `bakerydemo/templates/base.html:42-43` (`jquery-1.12.4.min.js`, `bootstrap.min.js`)
  - `bakerydemo/templates/includes/header.html:8-29` (`data-toggle="collapse"`, `#main-navigation`), `bakerydemo/templates/tags/top_menu.html:7` (`data-toggle="dropdown"`)
  - `bakerydemo/templates/tags/breadcrumbs.html:11` (`fa-home`), `bakerydemo/templates/includes/footer.html:9-27` (`fa-github`, `fa-twitter`, `fa-link`)
- **완료 상태**:
  - `jquery-1.12.4.min.js`, `bootstrap.min.js`, `html5shiv.min.js`, `respond.min.js`, `wagtailfontawesome`이 HTML에서 완전히 제거되고, 바닐라 JS와 인라인 SVG 등으로 대체되어 좁은 화면의 `☰` 메뉴 열기/닫기와 브레드크럼·푸터 아이콘이 원본 화면과 동일하게 동작한다.
- **내가 직접 해 볼 확인 방법**:
  1. 브라우저 개발자 도구(Network/Sources)에서 `jquery`, `bootstrap.min.js`, `html5shiv`, `respond`, `font-awesome` 요청이 0건이고 콘솔 오류가 없는지 확인
  2. 브라우저 창 너비를 좁혀 `☰` 버튼을 눌러 메뉴 열림/닫힘을 확인하고, 브레드크럼 홈 아이콘·푸터 3개 아이콘이 원본(`8040`)과 같아 보이는지 비교

### P6. 유저 핵심 기능 및 외부 연동 API 회귀 위험
- **함께 풀어야 하는 문제**: P1, P2, P3 (업그레이드 후 일괄 검증)
- **관련 기능**: **F2 (블로그 정렬·태그 필터)**, **F3 (빵 원산지·종류)**, **F4 (매장 영업시간·상태)**, **F6 (문의 폼→감사 화면)**, **F7 (`/api/v2/pages/` 응답)**
- **근거**:
  - F2 블로그: `bakerydemo/blog/models.py:170-210` (`-date_published` 정렬, `RoutablePageMixin` 태그 필터) — Wagtail 8.1 + `django-taggit` 동작 변동 가능성(추측)
  - F3 빵 / F4 매장: `bakerydemo/breads/models.py:101-145`, `bakerydemo/locations/models.py:185-198` (`is_open()`) — 모델/패널 변경 시 회귀 가능성(추측)
  - F6 문의: `bakerydemo/base/models.py:290-360` (`AbstractEmailForm`) — Django 6 폼 렌더러 변화 영향 가능성(추측)
  - F7 외부 연동 API: `bakerydemo/api.py:1-15`, `bakerydemo/urls.py:23` — Wagtail 8.1 API v2 soft deprecation 및 `meta` 키/값 변동 가능성(추측)
- **완료 상태**:
  - 원본(2022)에서 고정한 기능·API 테스트가 `.venv-next`에서 테스트·기대값 수정 없이 100% 통과한다.
- **내가 직접 해 볼 확인 방법**:
  1. `.\.venv-next\Scripts\python.exe manage.py test bakerydemo.tests` 전체 통과 확인
  2. 브라우저에서 `/blog/`(글 순서·`/blog/tags/baking/`), `/breads/`(원산지·종류), `/locations/`(영업시간·상태), `/contact-us/`(제출→감사 화면), `/api/v2/pages/`(JSON 키·`total_count=30`) 직접 확인

---

## 올리지 않은 줄 (차이 분석에서 제외한 항목과 이유)

- **`requirements/production.txt` 구버전 패키지 및 `settings/production.py`의 `STATICFILES_STORAGE` / `DEFAULT_FILE_STORAGE`**: 이번 작업 범위는 로컬 실행(`settings.dev` + `requirements/base.txt` + SQLite)이며 클라우드 운영 배포용 설정은 현재 업그레이드와 유저 화면/API 검증을 막지 않으므로 제외.
- **`django-dotenv==1.4.1` (`manage.py:5-9`, `wsgi.py:12-16`)**: 목표 환경에서 실제 차단 여부가 확인되지 않은 추측 항목이므로, `.venv-next` 설치·부팅 시 오류가 실제로 발생할 경우에만 P1에 편입하기로 하고 제외.
- **템플릿 `{% load wagtailcore_tags %}` 호환성 확인**: 현재 차단 근거가 없는 추측 항목이며 Wagtail 공식 호환 태그로 유지되므로, 목표 환경 테스트 실행 시 문제가 확인될 때만 다루기로 하고 제외.
