"""Refresh the local GitHub activity snapshot using public data visible to Actions."""
from collections import Counter
from datetime import date, datetime, timedelta, timezone
from json import dumps, loads
from os import environ
from pathlib import Path, PurePosixPath
from urllib.error import HTTPError
from urllib.parse import quote, urlencode, urlsplit
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
API_URL = "https://api.github.com"
GITHUB_URL = "https://github.com"
COMMIT_LIMIT = 30
LANGUAGES = {
    ".asm": "Assembly", ".bat": "Batchfile", ".c": "C", ".cc": "C++",
    ".clj": "Clojure", ".cpp": "C++", ".cs": "C#", ".cxx": "C++",
    ".dart": "Dart", ".el": "Emacs Lisp", ".ex": "Elixir", ".exs": "Elixir",
    ".fs": "F#", ".go": "Go", ".hpp": "C++", ".hs": "Haskell",
    ".ino": "Arduino", ".java": "Java", ".js": "JavaScript",
    ".jl": "Julia", ".jsx": "JavaScript", ".kt": "Kotlin",
    ".kts": "Kotlin", ".lua": "Lua", ".mjs": "JavaScript",
    ".pde": "Processing", ".php": "PHP", ".pl": "Perl", ".ps1": "PowerShell",
    ".py": "Python", ".pyi": "Python", ".r": "R", ".rb": "Ruby",
    ".rs": "Rust", ".scala": "Scala", ".sh": "Shell", ".sql": "SQL",
    ".swift": "Swift", ".ts": "TypeScript", ".tsx": "TypeScript",
    ".vhd": "VHDL", ".zig": "Zig", ".zsh": "Shell",
}
CALENDAR_QUERY = """
query($login: String!, $from: DateTime!, $to: DateTime!) {
  user(login: $login) {
    contributionsCollection(from: $from, to: $to) {
      contributionCalendar {
        weeks { contributionDays { date contributionCount } }
      }
    }
  }
}
"""


class GitHub:
    def __init__(self, token):
        self.token = token

    def request(self, path, token, body=None):
        headers = {
            "Accept": "application/vnd.github+json",
            "User-Agent": "github-profile-weekly-stats",
        }
        if token:
            headers["Authorization"] = f"Bearer {token}"
        if body is not None:
            headers["Content-Type"] = "application/json"
            body = dumps(body).encode()
        with urlopen(Request(f"{API_URL}{path}", data=body, headers=headers), timeout=20) as response:
            return loads(response.read()), response.headers

    def graphql(self, query, variables):
        result, _ = self.request("/graphql", self.token, {"query": query, "variables": variables})
        if result.get("errors"):
            raise RuntimeError(result["errors"][0]["message"])
        return result["data"]

    def rest(self, path, **params):
        if params:
            path += "?" + urlencode(params)
        try:
            return self.request(path, self.token)
        except HTTPError as exc:
            if exc.code not in (401, 403, 404):
                raise
        # An installation token may be restricted to the profile repository.
        return self.request(path, None)

    def rest_pages(self, path, **params):
        page = 1
        while True:
            payload, headers = self.rest(path, per_page=100, page=page, **params)
            yield payload
            if 'rel="next"' not in headers.get("Link", ""):
                return
            page += 1


def calendar_days(github, owner, start, end):
    variables = {
        "login": owner,
        "from": f"{start}T00:00:00Z",
        "to": f"{end}T23:59:59Z",
    }
    profile = github.graphql(CALENDAR_QUERY, variables)["user"]
    if not profile:
        raise ValueError("GitHub returned no matching user.")

    weeks = profile["contributionsCollection"]["contributionCalendar"]["weeks"]
    days = {}
    for week in weeks:
        for item in week["contributionDays"]:
            day, count = date.fromisoformat(item["date"]), item["contributionCount"]
            if start <= day <= end:
                if day in days or type(count) is not int or count < 0:
                    raise ValueError("The contribution calendar returned an invalid or duplicate day.")
                days[day] = count
    if len(days) != (end - start).days + 1:
        raise ValueError("GitHub returned an incomplete contribution calendar.")
    return {day.isoformat(): days[day] for day in sorted(days) if days[day]}


def public_projects(github, owner):
    repos = github.rest_pages(f"/users/{quote(owner)}/repos", type="owner", sort="full_name")
    return {
        repo["name"]: repo
        for page in repos
        for repo in page
        if not repo["private"] and not repo["fork"]
        and repo.get("visibility", "public") == "public"
        and repo["owner"]["login"].casefold() == owner.casefold()
        and repo["name"].casefold() != owner.casefold()
    }


def percentages(distribution):
    entries = sorted(distribution.items(), key=lambda item: (-item[1], item[0]))
    if len(entries) > 4:
        entries = entries[:3] + [("Other", sum(count for _, count in entries[3:]))]
    total = sum(count for _, count in entries)
    results = [[name, 100 * count // total] for name, count in entries]
    remainders = sorted(range(len(entries)), key=lambda i: (-(100 * entries[i][1] % total), i))
    for i in remainders[:100 - sum(value for _, value in results)]:
        results[i][1] += 1
    return results


def commit_sample(github, owner, repo, start, end):
    base = f"/repos/{quote(owner)}/{quote(repo['name'])}"
    branch = repo["default_branch"]
    if not branch:
        raise ValueError("The sampled public repository has no default branch.")
    # Check each returned author.login locally. The server-side author filter can omit attributed commits.
    queries, _ = github.rest(
        f"{base}/commits", sha=branch, per_page=COMMIT_LIMIT,
        since=f"{start}T00:00:00Z", until=f"{end}T23:59:59Z",
    )
    commits = {}
    for entry in queries:
        account = entry["author"]
        if not account or account["login"].casefold() != owner.casefold():
            continue
        stamp = datetime.fromisoformat(entry["commit"]["author"]["date"].replace("Z", "+00:00"))
        stamp = stamp.astimezone(timezone.utc)
        if start <= stamp.date() <= end:
            commits[entry["sha"]] = stamp
    return base, branch, commits


def sample_languages(github, base, commits):
    languages = Counter()
    classified = 0
    for sha in commits:
        detected = {
            LANGUAGES[suffix]
            for page in github.rest_pages(f"{base}/commits/{quote(sha)}")
            for entry in page["files"]
            for suffix in [PurePosixPath(entry["filename"]).suffix.lower()]
            if suffix in LANGUAGES
        }
        if detected:
            classified += 1
            languages.update(detected)
    return percentages(languages), classified


def refresh(github, owner, stats, today):
    # Use a full year of closed UTC days. Today's partial day does not interrupt a streak.
    end = today - timedelta(days=1)
    start = end - timedelta(days=364)
    active_days = calendar_days(github, owner, start, end)
    projects = public_projects(github, owner)
    repository = stats.get("commit_repository")
    if not repository:
        source_path = urlsplit(stats["commit_feed"]).path.split("/")
        repository = source_path[2]
    if repository not in projects:
        raise ValueError(f"The sampled repository {repository!r} is no longer an owned public source.")

    repo_counts = Counter(repo["language"] for repo in projects.values() if repo.get("language"))
    base, branch, commits = commit_sample(github, owner, projects[repository], start, end)
    commit_languages, classified = sample_languages(github, base, commits)
    public_repo = f"{GITHUB_URL}/{quote(owner)}/{quote(repository)}"
    commit_feed = f"{public_repo}/commits/{quote(branch, safe='')}"
    commit_url = f"{public_repo}/commit/{next(iter(commits))}" if commits else commit_feed
    return {
        **stats,
        "date": today.isoformat(),
        "calendar_start": start.isoformat(),
        "calendar_end": end.isoformat(),
        "active_days": active_days,
        "public_project_count": len(projects),
        "repo_sample_size": sum(repo_counts.values()),
        "repo_languages": percentages(repo_counts),
        "commit_repository": repository,
        "commit_feed": commit_feed,
        "commit_url": commit_url,
        "commit_sample_size": len(commits),
        "commit_language_sample_size": classified,
        "commit_timestamps": [stamp.isoformat().replace("+00:00", "Z") for stamp in commits.values()],
        "commit_languages": commit_languages,
    }


def main():
    token = environ.get("PROFILE_STATS_TOKEN")
    if not token:
        raise SystemExit("Set PROFILE_STATS_TOKEN to an Actions token authorized for GitHub's GraphQL API.")

    path = ROOT / "profile.json"
    profile = loads(path.read_text(encoding="utf-8"))
    owner = profile["username"]
    if environ.get("GITHUB_REPOSITORY_OWNER", owner).casefold() != owner.casefold():
        raise SystemExit("The workflow owner does not match the profile being refreshed.")

    try:
        profile["stats"] = refresh(GitHub(token), owner, profile["stats"], datetime.now(timezone.utc).date())
    except (KeyError, OSError, ValueError, RuntimeError) as exc:
        raise SystemExit(f"Public statistics refresh failed. Previous snapshot kept. {exc}") from None

    temporary = path.with_suffix(".tmp")
    temporary.write_bytes((dumps(profile, indent=2, ensure_ascii=False) + "\n").encode())
    temporary.replace(path)
    print(f"Refreshed public GitHub snapshot on {profile['stats']['date']}.")


if __name__ == "__main__":
    main()
