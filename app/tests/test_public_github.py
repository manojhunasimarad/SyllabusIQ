import json
import unittest
from urllib.parse import urlsplit
from urllib.error import URLError
from unittest.mock import patch

from syllabusiq import public_github
from syllabusiq.library import Refused


def repository(name, stars, license="MIT", pushed="2027-01-01T00:00:00Z"):
    return {"full_name": name, "stargazers_count": stars, "description": "A public project",
            "license": {"spdx_id": license} if license else None, "updated_at": pushed, "pushed_at": pushed}


class PublicGitHub(unittest.TestCase):
    def test_search_filters_detected_licenses_sorts_and_uses_only_the_fixed_api_host(self):
        payload = {"items": [repository("org/mit", 30), repository("org/gpl", 20, "GPL-3.0"),
                             repository("org/unknown", 100, "NOASSERTION"), repository("org/none", 200, None)]}
        with patch("syllabusiq.public_github._request", return_value=payload) as request:
            results = public_github.search_repositories("vector search", "stars", "open")
        self.assertEqual([r["full_name"] for r in results], ["org/mit", "org/gpl"])
        request.assert_called_once_with("/search/repositories", {"q": "vector search", "sort": "stars", "order": "desc", "per_page": 100})

    def test_license_filter_is_sent_to_github_and_rechecked_in_the_response(self):
        with patch("syllabusiq.public_github._request", return_value={"items": [repository("org/mit", 5), repository("org/gpl", 9, "GPL-3.0")]}) as request:
            results = public_github.search_repositories("tokenizer", "updated", "MIT")
        self.assertEqual([r["full_name"] for r in results], ["org/mit"])
        self.assertEqual(request.call_args.args[1]["q"], "tokenizer license:mit")
        self.assertEqual(request.call_args.args[1]["sort"], "updated")

    def test_recent_activity_uses_push_dates_and_seed_repositories_are_pinned(self):
        payload = {"items": [repository("org/old", 50, pushed="2026-01-01T00:00:00Z"),
                             repository("org/new", 3, pushed="2027-01-01T00:00:00Z")]}
        with patch("syllabusiq.public_github._request", return_value=payload):
            results = public_github.search_repositories("python", "updated", "open")
        self.assertEqual([r["full_name"] for r in results], ["org/new", "org/old"])
        with patch("syllabusiq.public_github.repository", side_effect=lambda name: repository(name, 1)) as fetch:
            repos, unavailable = public_github.starter_repositories()
        self.assertEqual(fetch.call_count, len(public_github.STARTER_REPOSITORIES))
        self.assertEqual([r["full_name"] for r in repos], list(public_github.STARTER_REPOSITORIES))
        self.assertEqual(unavailable, [])

    def test_invalid_query_and_options_are_refused_before_network_access(self):
        with patch("syllabusiq.public_github._request") as request:
            for query, sort, license in (("", "stars", "open"), ("x" * 121, "stars", "open"), ("ok", "newest", "open"), ("ok", "stars", "unknown")):
                with self.assertRaises(Refused):
                    public_github.search_repositories(query, sort, license)
        request.assert_not_called()

    def test_request_destination_is_hard_coded_and_redirects_stay_on_github(self):
        response = type("Response", (), {"__enter__": lambda self: self, "__exit__": lambda *args: None,
                                          "read": lambda self, _: json.dumps({"items": []}).encode()})()
        with patch("syllabusiq.public_github._open", return_value=response) as opened:
            public_github._request("/search/repositories", {"q": "embeddings"})
        self.assertEqual(urlsplit(opened.call_args.args[0].full_url).hostname, "api.github.com")
        handler = public_github._GitHubRedirect()
        self.assertIsNone(handler.redirect_request(None, None, 302, "", {}, "https://example.org/"))

    def test_network_failures_are_actionable_not_empty_successes(self):
        with patch("syllabusiq.public_github._open", side_effect=URLError("secret detail")):
            with self.assertRaisesRegex(public_github.SourceUnavailable, "unavailable"):
                public_github._request("/search/repositories", {"q": "x"})

    def test_trending_sort_only_uses_measured_star_snapshots(self):
        repos = [{"full_name": "org/a", "stars": 100, "star_change": None},
                 {"full_name": "org/b", "stars": 5, "star_change": 8},
                 {"full_name": "org/c", "stars": 80, "star_change": -1}]
        ranked = public_github.sort_starters(repos, "trending")
        self.assertEqual([r["full_name"] for r in ranked], ["org/b", "org/c", "org/a"])


if __name__ == "__main__":
    unittest.main()
