import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import seo_rank_checker as checker  # noqa: E402


class SerpParserTests(unittest.TestCase):
    def test_google_redirect_link_is_extracted(self):
        html = """
        <html><body>
          <a href="/url?q=https%3A%2F%2Fexample.com%2Fpost%3Futm_source%3Dgoogle&sa=U">
            <h3>Example Post</h3>
          </a>
        </body></html>
        """

        results = checker.parse_serp_html(html, "google")

        self.assertEqual(len(results), 1)
        self.assertEqual(results[0].rank, 1)
        self.assertEqual(results[0].title, "Example Post")
        self.assertEqual(results[0].url, "https://example.com/post")

    def test_bing_algo_block_is_extracted(self):
        html = """
        <html><body>
          <ol id="b_results">
            <li class="b_algo">
              <h2><a href="https://example.com/a">Example A</a></h2>
            </li>
            <li class="b_algo">
              <h2><a href="https://other.example.org/b">Other B</a></h2>
            </li>
          </ol>
        </body></html>
        """

        results = checker.parse_serp_html(html, "bing")

        self.assertEqual([result.url for result in results], ["https://example.com/a", "https://other.example.org/b"])
        self.assertEqual([result.rank for result in results], [1, 2])

    def test_target_domain_and_path_matching(self):
        domain_matcher = checker.TargetMatcher("example.com")
        path_matcher = checker.TargetMatcher("https://example.com/blog")

        self.assertTrue(domain_matcher.matches("https://www.example.com/blog/post"))
        self.assertTrue(path_matcher.matches("https://example.com/blog/post"))
        self.assertFalse(path_matcher.matches("https://example.com/other/post"))
        self.assertFalse(domain_matcher.matches("https://not-example.com/blog/post"))

    def test_bing_redirect_decode(self):
        encoded = "a1aHR0cHM6Ly9leGFtcGxlLmNvbS9iaW5nLXBvc3Q"
        href = f"https://www.bing.com/ck/a?u={encoded}"

        candidate = checker.first_external_candidate(href, "bing")

        self.assertEqual(candidate, "https://example.com/bing-post")

    def test_google_javascript_required_page_is_blocked(self):
        html = """
        <html><body>
          <noscript>
            <meta content="0;url=/httpservice/retry/enablejs?sei=abc" http-equiv="refresh">
            JavaScriptを有効にしてください。
          </noscript>
        </body></html>
        """

        self.assertTrue(checker.looks_blocked(html))

    def test_empty_saved_serp_is_not_reported_as_rank_missing(self):
        html_path = ROOT / ".test_empty_serp.html"
        html_path.write_text("<html><body>No organic links here</body></html>", encoding="utf-8")
        try:
            result = checker.check_keyword(
                keyword="example keyword",
                matcher=checker.TargetMatcher("example.com"),
                engine="google",
                max_rank=10,
                per_page=10,
                sleep_seconds=0,
                timeout=1,
                language="ja",
                country="jp",
                market="ja-JP",
                output_dir=ROOT,
                should_save_html=False,
                html_files=[html_path],
            )
        finally:
            html_path.unlink(missing_ok=True)

        self.assertEqual(result.status, "no_results")
        self.assertEqual(result.searched_results, 0)


if __name__ == "__main__":
    unittest.main()
