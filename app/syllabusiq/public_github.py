"""Allowlisted public GitHub repository metadata; never sends project or book text."""
from __future__ import annotations

import json
import re
from concurrent.futures import ThreadPoolExecutor
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode, urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

from .library import Refused

API = "https://api.github.com"
MAX_RESPONSE = 2_000_000
STARTER_REPOSITORIES = (
    "Ebazhanov/linkedin-skill-assessments-quizzes",
    "wdndev/llm_interview_note",
    "adongwanai/AgentGuide",
    "liyupi/codefather",
    "liyupi/mianshiya",
    "WeThinkIn/AIGC-Interview-Book",
    "ombharatiya/ai-system-design-guide",
    "amitshekhariitbhu/ai-engineering-interview-questions",
    "datawhalechina/daily-interview",
    "Natively-AI-assistant/natively-cluely-ai-assistant",
    "315386775/DeepLearing-Interview-Awesome-2024",
)
LICENSE_QUALIFIERS = {"MIT": "mit", "Apache-2.0": "apache-2.0", "BSD-3-Clause": "bsd-3-clause", "GPL-3.0": "gpl-3.0"}
OPEN_SOURCE_LICENSES = frozenset({
    "0BSD", "AFL-3.0", "AGPL-3.0", "Apache-2.0", "APSL-2.0", "Artistic-2.0", "BSD-2-Clause", "BSD-3-Clause",
    "BSL-1.0", "CDDL-1.0", "ECL-2.0", "EPL-1.0", "EPL-2.0", "EUPL-1.2", "GPL-2.0", "GPL-3.0", "ISC",
    "LGPL-2.1", "LGPL-3.0", "MIT", "MPL-2.0", "MS-PL", "NCSA", "OFL-1.1", "OSL-3.0", "PostgreSQL",
    "Unlicense", "UPL-1.0", "WTFPL", "Zlib",
})


class SourceUnavailable(RuntimeError):
    """A public source could not be reached or did not return usable metadata."""


class RepositoryNotFound(SourceUnavailable):
    pass


class _GitHubRedirect(HTTPRedirectHandler):
    def redirect_request(self, request, fp, code, message, headers, new_url):
        target = urlsplit(new_url)
        if target.scheme != "https" or target.hostname != "api.github.com":
            return None
        return super().redirect_request(request, fp, code, message, headers, new_url)


def _open(request, timeout):
    return build_opener(_GitHubRedirect()).open(request, timeout=timeout)


def _request(path: str, params: dict | None = None) -> dict:
    url = API + path + (("?" + urlencode(params)) if params else "")
    request = Request(url, headers={"Accept": "application/vnd.github+json", "User-Agent": "SyllabusIQ-local-research"})
    try:
        with _open(request, timeout=8) as response:
            raw = response.read(MAX_RESPONSE + 1)
    except HTTPError as e:
        e.close()
        if e.code == 404:
            raise RepositoryNotFound("That public repository is no longer available.") from None
        if e.code in (403, 429):
            raise SourceUnavailable("GitHub's public API is rate-limited right now. Try again later or use the browser search links.") from None
        if e.code == 422:
            raise Refused("GitHub could not interpret that search. Try simpler words.") from None
        raise SourceUnavailable("GitHub's public API could not complete the request. Try again later.") from None
    except (URLError, TimeoutError, OSError):
        raise SourceUnavailable("GitHub's public API is unavailable right now. Check your connection or use the browser search links.") from None
    if len(raw) > MAX_RESPONSE:
        raise SourceUnavailable("GitHub returned too much metadata. Narrow the search and try again.")
    try:
        result = json.loads(raw)
    except (ValueError, RecursionError):
        raise SourceUnavailable("GitHub returned an unreadable response. Try again later.") from None
    if not isinstance(result, dict):
        raise SourceUnavailable("GitHub returned an unexpected response. Try again later.")
    return result


def _repository(data: dict) -> dict | None:
    full_name = data.get("full_name")
    if not isinstance(full_name, str) or not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", full_name):
        return None
    if any(part in (".", "..") for part in full_name.split("/")):
        return None
    license_data = data.get("license")
    spdx = license_data.get("spdx_id") if isinstance(license_data, dict) else None
    stars = data.get("stargazers_count")
    if isinstance(stars, bool) or not isinstance(stars, int) or stars < 0:
        return None
    description = data.get("description")
    return {
        "full_name": full_name,
        "url": f"https://github.com/{full_name}",
        "description": description[:500] if isinstance(description, str) else "",
        "stars": stars,
        "license": spdx if isinstance(spdx, str) and spdx not in ("", "NOASSERTION") else None,
        "updated_at": data.get("updated_at") if isinstance(data.get("updated_at"), str) else "",
        "pushed_at": data.get("pushed_at") if isinstance(data.get("pushed_at"), str) else "",
    }


def _repo_path(full_name: str) -> str:
    if not isinstance(full_name, str) or not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", full_name) or any(part in (".", "..") for part in full_name.split("/")):
        raise Refused("Choose a repository owner and name.")
    return "/repos/" + full_name


def search_repositories(query: str, sort: str, license_filter: str) -> list[dict]:
    if not isinstance(query, str) or not query.strip() or len(query) > 120 or any(ord(c) < 32 for c in query):
        raise Refused("Enter a search of 1 to 120 plain-text characters.")
    if sort not in ("stars", "updated", "trending") or license_filter not in ("open", *LICENSE_QUALIFIERS):
        raise Refused("Choose a supported sort and license filter.")
    words = query.strip()
    if license_filter in LICENSE_QUALIFIERS:
        words += " license:" + LICENSE_QUALIFIERS[license_filter]
    api_sort = "updated" if sort == "updated" else "stars"
    result = _request("/search/repositories", {"q": words, "sort": api_sort, "order": "desc", "per_page": 100})
    items = result.get("items")
    if not isinstance(items, list):
        raise SourceUnavailable("GitHub returned an unexpected repository list. Try again later.")
    repos = [repo for item in items if isinstance(item, dict) and (repo := _repository(item))]
    if license_filter == "open":
        repos = [repo for repo in repos if repo["license"] in OPEN_SOURCE_LICENSES]
    elif license_filter in LICENSE_QUALIFIERS:
        repos = [repo for repo in repos if repo["license"] == license_filter]
    if sort == "updated":
        repos.sort(key=lambda repo: repo["pushed_at"], reverse=True)
    else:
        repos.sort(key=lambda repo: repo["stars"], reverse=True)
    return repos[:100]


def repository(full_name: str) -> dict | None:
    data = _request(_repo_path(full_name))
    return _repository(data)


def starter_repositories() -> tuple[list[dict], list[str]]:
    def fetch(name):
        try:
            return repository(name)
        except RepositoryNotFound:
            return None

    with ThreadPoolExecutor(max_workers=4) as pool:
        entries = list(pool.map(fetch, STARTER_REPOSITORIES))
    missing = [name for name, repo in zip(STARTER_REPOSITORIES, entries) if repo is None]
    return [repo for repo in entries if repo is not None], missing


def sort_starters(repositories: list[dict], sort: str) -> list[dict]:
    if sort not in ("stars", "updated", "trending"):
        raise Refused("Choose a supported sort.")
    if sort == "updated":
        return sorted(repositories, key=lambda repo: repo["pushed_at"], reverse=True)
    if sort == "stars":
        return sorted(repositories, key=lambda repo: repo["stars"], reverse=True)
    return sorted(repositories, key=lambda repo: (repo.get("star_change") is not None, repo.get("star_change") or 0, repo["stars"]), reverse=True)
