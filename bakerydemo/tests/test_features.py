import datetime as real_datetime
import json
from pathlib import Path
from unittest.mock import patch

from bs4 import BeautifulSoup
from django.apps import apps
from django.conf import settings
from django.core.management import call_command
from django.test import Client, TestCase

EXPECTED_DIR = Path(__file__).resolve().parent / "expected"


def _load_expected(filename):
    with open(EXPECTED_DIR / filename, encoding="utf-8") as f:
        return json.load(f)


class _FixedMondayOpen(real_datetime.datetime):
    @classmethod
    def now(cls, tz=None):
        return cls(2026, 12, 7, 10, 0, 0)  # 월요일 10:00 (Reykjavik 09:00-18:00 영업 중)


class _FixedMondayClosed(real_datetime.datetime):
    @classmethod
    def now(cls, tz=None):
        return cls(2026, 12, 7, 22, 0, 0)  # 월요일 22:00 (영업 종료)


class _FixedTuesdayQuirk(real_datetime.datetime):
    @classmethod
    def now(cls, tz=None):
        # 원본 버그 유지: LocationPage.is_open()이 strftime('%a').upper() ('TUE')로 조회하지만
        # DB에는 'TUES'로 저장되어 있어 화요일 영업시간 중에도 항상 닫힘으로 표시된다.
        return cls(2026, 12, 8, 10, 0, 0)


class BakerydemoFeatureTests(TestCase):
    """원본 2022(legacy-start) 동작을 그대로 고정하는 기능 중심 테스트."""

    @classmethod
    def setUpTestData(cls):
        # wagtail.core 직접 import를 피해 Wagtail 2.16 -> 8.1 전 구간에서 테스트 파일 무수정 호환 유지
        Site = apps.get_model("wagtailcore", "Site")
        Page = apps.get_model("wagtailcore", "Page")

        if Site.objects.filter(hostname="localhost").exists():
            Site.objects.get(hostname="localhost").delete()
        if Page.objects.filter(title="Welcome to your new Wagtail site!").exists():
            Page.objects.get(title="Welcome to your new Wagtail site!").delete()

        fixture_file = Path(settings.PROJECT_DIR) / "base" / "fixtures" / "bakerydemo.json"
        call_command("loaddata", str(fixture_file), verbosity=0)
        call_command("update_index", verbosity=0)

        cls.baseline = _load_expected("baseline.json")
        cls.expected_api_pages = _load_expected("api_pages.json")

    def setUp(self):
        self.client = Client(HTTP_HOST="127.0.0.1:8000")

    # F1. 메뉴: 홈과 위 메뉴로 모든 화면에 간다. 좁은 화면에서는 ☰ 단추로 메뉴가 열린다
    def test_f1_menu_and_mobile_toggle(self):
        exp = self.baseline["f1_menu"]
        resp = self.client.get("/")
        self.assertEqual(resp.status_code, exp["home_status"])

        soup = BeautifulSoup(resp.content, "html.parser")
        self.assertIn(exp["home_title_text"], soup.get_text(" ", strip=True))

        nav = soup.find(id=exp["mobile_menu_target_id"])
        self.assertIsNotNone(nav, "상단 내비게이션(#main-navigation)이 존재해야 한다")

        # 좁은 화면용 모바일 메뉴 버튼 존재 확인 (Bootstrap data-toggle 제거 후에도 통과하도록 aria-label/텍스트 기준)
        mobile_btn = soup.find("button", attrs={"aria-label": "Mobile menu"})
        self.assertIsNotNone(mobile_btn, "모바일 메뉴(☰) 단추가 존재해야 한다")

        # 상단 메뉴 6개 순서와 링크 일치 및 모든 대상 화면 200 OK 확인
        actual_links = [
            {"text": a.get_text(" ", strip=True), "href": a.get("href")}
            for a in nav.select("ul > li > a[href]")
        ]
        self.assertEqual(actual_links, exp["menu_links"])

        for item in exp["menu_links"]:
            page_resp = self.client.get(item["href"])
            self.assertEqual(
                page_resp.status_code,
                200,
                f"상단 메뉴 '{item['text']}'({item['href']}) 화면이 열려야 한다",
            )

    # F2. 블로그: 글 목록의 순서가 그대로이고, 태그를 누르면 그 태그의 글만 남는다
    def test_f2_blog_order_and_tag_filter(self):
        exp = self.baseline["f2_blog"]
        resp = self.client.get(exp["index_url"])
        self.assertEqual(resp.status_code, exp["index_status"])

        soup = BeautifulSoup(resp.content, "html.parser")
        # 사용자가 보는 글 제목 순서가 원본과 정확히 같아야 한다
        main_text = soup.find("main").get_text("\n", strip=True)
        positions = []
        for title in exp["post_titles_in_order"]:
            pos = main_text.find(title)
            self.assertNotEqual(pos, -1, f"블로그 목록에 '{title}' 글이 보여야 한다")
            positions.append(pos)
        self.assertEqual(
            positions,
            sorted(positions),
            "블로그 글 목록 표시 순서가 원본과 같아야 한다",
        )

        # 원본 태그 링크 8개 존재 확인
        page_hrefs = {a.get("href") for a in soup.select("main a[href]")}
        for tag in exp["tag_links"]:
            self.assertIn(tag["href"], page_hrefs, f"태그 링크 '{tag['href']}'가 보여야 한다")

        # 태그 클릭(/blog/tags/baking/) 시 해당 태그의 글만 남는다
        # (원본 버그 참고: tag_archive 뷰는 context에 page를 넘기지 않아 태그 목록 바가 비어 있다)
        tag_resp = self.client.get(exp["sample_tag_url"])
        self.assertEqual(tag_resp.status_code, exp["sample_tag_status"])
        tag_main_text = BeautifulSoup(tag_resp.content, "html.parser").find("main").get_text(" ", strip=True)

        for expected_title in exp["sample_tag_titles"]:
            self.assertIn(expected_title, tag_main_text)
        for other_title in exp["post_titles_in_order"]:
            if other_title not in exp["sample_tag_titles"]:
                self.assertNotIn(
                    other_title,
                    tag_main_text,
                    f"태그 필터 화면에 다른 글 '{other_title}'이 나오면 안 된다",
                )

    # F3. 빵: 빵마다 원산지와 종류가 보인다
    def test_f3_breads_origin_and_type(self):
        exp = self.baseline["f3_breads"]
        resp = self.client.get(exp["index_url"])
        self.assertEqual(resp.status_code, exp["index_status"])

        BreadPage = apps.get_model("breads", "BreadPage")
        self.assertEqual(BreadPage.objects.live().count(), exp["bread_count"])

        for sample in exp["samples"]:
            detail_resp = self.client.get(sample["url"])
            self.assertEqual(detail_resp.status_code, sample["status"])
            text = BeautifulSoup(detail_resp.content, "html.parser").find("main").get_text(" ", strip=True)
            self.assertIn(sample["title"], text)
            self.assertIn(sample["origin"], text)
            self.assertIn(sample["type"], text)

    # F4. 매장: 영업시간과 영업 상태 문구가 보인다
    def test_f4_locations_hours_and_open_status(self):
        exp = self.baseline["f4_locations"]
        resp = self.client.get(exp["index_url"])
        self.assertEqual(resp.status_code, exp["index_status"])

        LocationPage = apps.get_model("locations", "LocationPage")
        self.assertEqual(LocationPage.objects.live().count(), exp["location_count"])

        # 고정 시각 1: 월요일 10:00 (영업 중) + 7일 영업시간 표시 확인
        with patch("bakerydemo.locations.models.datetime", _FixedMondayOpen):
            r_open = self.client.get(exp["sample_url"])
            self.assertEqual(r_open.status_code, 200)
            open_text = BeautifulSoup(r_open.content, "html.parser").find("main").get_text(" ", strip=True)
            self.assertIn(exp["open_status_monday_10am"], open_text)
            for line in exp["hours_lines"]:
                self.assertIn(line, open_text)

        # 고정 시각 2: 월요일 22:00 (영업 종료)
        with patch("bakerydemo.locations.models.datetime", _FixedMondayClosed):
            r_closed = self.client.get(exp["sample_url"])
            self.assertEqual(r_closed.status_code, 200)
            closed_text = BeautifulSoup(r_closed.content, "html.parser").find("main").get_text(" ", strip=True)
            self.assertIn(exp["closed_status_monday_10pm"], closed_text)

        # 고정 시각 3: 화요일 10:00 — 원본 버그 유지 확인 ('TUE' vs 'TUES' 불일치로 닫힘 문구 표시)
        with patch("bakerydemo.locations.models.datetime", _FixedTuesdayQuirk):
            r_tue = self.client.get(exp["sample_url"])
            self.assertEqual(r_tue.status_code, 200)
            tue_text = BeautifulSoup(r_tue.content, "html.parser").find("main").get_text(" ", strip=True)
            self.assertIn(exp["tuesday_10am_original_bug_status"], tue_text)

    # F5. 검색: 검색하면 맞는 글 · 빵 · 매장이 나온다
    def test_f5_search_matches_blog_bread_location(self):
        exp = self.baseline["f5_search"]
        for query, data in exp.items():
            resp = self.client.get("/search/", {"q": query})
            self.assertEqual(resp.status_code, data["status"], f"검색어 '{query}' 응답 오류")
            main_text = BeautifulSoup(resp.content, "html.parser").find("main").get_text(" ", strip=True)
            for title in data["titles"]:
                self.assertIn(title, main_text, f"검색어 '{query}' 결과에 '{title}'이 보여야 한다")

    # F6. 문의: 문의를 보내면 감사 화면이 뜬다
    def test_f6_contact_form_submission_shows_thank_you(self):
        exp = self.baseline["f6_contact"]
        get_resp = self.client.get(exp["url"])
        self.assertEqual(get_resp.status_code, exp["get_status"])

        soup = BeautifulSoup(get_resp.content, "html.parser")
        field_names = {el.get("name") for el in soup.select("form [name]")}
        for field in exp["required_fields"]:
            self.assertIn(field, field_names, f"문의 폼에 필수 필드 '{field}'가 있어야 한다")

        post_resp = self.client.post(
            exp["url"],
            {
                "subject": "Test inquiry",
                "your_name": "Tester",
                "your_email": "tester@example.com",
                "purpose": exp["purpose_choice"],
                "body": "Hello bakery!",
            },
        )
        self.assertEqual(post_resp.status_code, exp["post_status"])
        thanks_text = BeautifulSoup(post_resp.content, "html.parser").find("main").get_text(" ", strip=True)
        for phrase in exp["thank_you_phrases"]:
            self.assertIn(phrase, thanks_text)

    # F7. 외부 연동 API: /api/v2/pages/ 응답의 항목 이름과 값이 그대로다
    def test_f7_api_v2_pages_schema_and_values(self):
        resp = self.client.get("/api/v2/pages/")
        self.assertEqual(resp.status_code, 200)
        actual = resp.json()
        expected = self.expected_api_pages

        self.assertEqual(sorted(actual.keys()), sorted(expected.keys()))
        self.assertEqual(actual["meta"], expected["meta"])
        self.assertEqual(len(actual["items"]), len(expected["items"]))
        self.assertEqual(actual["items"], expected["items"])

    # F8. 데이터: DB의 페이지와 이미지가 그대로다
    def test_f8_db_pages_and_images_preserved(self):
        exp = self.baseline["f8_data"]
        Page = apps.get_model("wagtailcore", "Page")
        Image = apps.get_model("wagtailimages", "Image")

        self.assertEqual(Page.objects.count(), exp["total_pages"])
        self.assertEqual(Page.objects.live().count(), exp["live_pages"])
        self.assertEqual(Image.objects.count(), exp["total_images"])

        model_map = {
            "HomePage": ("base", "HomePage"),
            "BreadsIndexPage": ("breads", "BreadsIndexPage"),
            "BreadPage": ("breads", "BreadPage"),
            "LocationsIndexPage": ("locations", "LocationsIndexPage"),
            "LocationPage": ("locations", "LocationPage"),
            "BlogIndexPage": ("blog", "BlogIndexPage"),
            "BlogPage": ("blog", "BlogPage"),
            "GalleryPage": ("base", "GalleryPage"),
            "FormPage": ("base", "FormPage"),
            "StandardPage": ("base", "StandardPage"),
        }
        for name, expected_count in exp["counts_by_type"].items():
            app_label, model_name = model_map[name]
            model = apps.get_model(app_label, model_name)
            self.assertEqual(model.objects.count(), expected_count, f"{name} 건수가 원본과 같아야 한다")
