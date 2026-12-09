# 현재 문제 진단 (2022 원본 기준)

## 1. 멈춘 버전 및 의존성 사슬

원본 가상환경(`.venv`, `../setup/lock-2022.txt` 기반)에서 직접 확인한 버전:

| 구성 | 현재 판 (2022) | 목표 판 | 호환성 / 문제 요약 |
|---|---|---|---|
| Python | `3.10.22` | `3.12.x` | 목표인 Wagtail 8.1은 Python 3.11+만 지원 |
| Django | `4.0.10` | `6.x` | Wagtail 5.0부터 Django 4.0 지원 종료 |
| Wagtail | `2.16.3` | `8.1.x` | Python 3.12 지원은 Wagtail 5.2부터 |
| Pillow | `9.5.0` | 현행 (`>=11`) | Wagtail 2.16이 Pillow `<10`으로 묶어 Python 3.12 휠 부재 + 다수 보안 취약점 |
| `wagtailfontawesome` | `1.1.x` | 제거 | `pkg_resources` deprecation 경고 발생, Wagtail 8.1 / 최신 환경 미호환 |

## 2. 코드 호환성 주요 변경 지점 (사전 스캔)

- **`wagtail.core` 모듈 경로 제거** (Wagtail 3.0+ → `wagtail`):
  - `bakerydemo/urls.py`, `bakerydemo/settings/base.py`, `bakerydemo/base/blocks.py`, `bakerydemo/base/models.py`, `bakerydemo/blog/models.py`, `bakerydemo/breads/models.py`, `bakerydemo/locations/models.py`, `bakerydemo/search/views.py` 등
- **`wagtail.admin.edit_handlers` 및 `StreamFieldPanel` 제거** (Wagtail 3.0+ → `wagtail.admin.panels.FieldPanel`):
  - `bakerydemo/base/models.py`, `bakerydemo/blog/models.py`, `bakerydemo/breads/models.py`, `bakerydemo/locations/models.py`
- **`StreamField` `use_json_field`** (Wagtail 3.0+ 도입 / 6.0+ 기본값 및 제거):
  - `base`, `blog`, `breads`, `locations` 모델 및 기존 마이그레이션 호환 필요
- **`wagtailfontawesome` 및 `fa-*` 아이콘**:
  - `bakerydemo/settings/base.py` (`INSTALLED_APPS`), `bakerydemo/base/blocks.py`, `bakerydemo/base/wagtail_hooks.py`
  - `bakerydemo/templates/includes/head.html` (`{% load wagtailfontawesome %}{% fontawesome_css %}`)

## 3. 지원 종료 프런트엔드 자산

| 파일 / 위치 | 현재 상태 | 실제 사용처 |
|---|---|---|
| `bakerydemo/templates/base.html:42-43` | `jquery-1.12.4.min.js`, `bootstrap.min.js` (3.3.7) | `header.html`의 모바일 `☰` 토글(`data-toggle="collapse"`, `#main-navigation`) |
| `bakerydemo/templates/includes/head.html:46-47` | `html5shiv.min.js`, `respond.min.js` | IE8 전용 조건부 주석 |
| `bakerydemo/templates/includes/footer.html:9-27` | `fa-github`, `fa-twitter`, `fa-link` (`fa-stack`) | 푸터 소셜 링크 3개 |
| `bakerydemo/templates/tags/breadcrumbs.html:11` | `fa-home` | 브레드크럼 홈 아이콘 |

## 4. 테스트 부재

- 현재 저장소에 테스트 파일 **0개**. 업그레이드 전 기능 중심 테스트로 원본 동작을 고정해야 함.
