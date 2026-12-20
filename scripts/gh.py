"""Données GitHub publiques du profil, et petits utilitaires partagés.

Sans GITHUB_TOKEN, passe par la CLI gh (pratique en local). Bibliothèque standard uniquement.
Seules les données publiques sont lues : dépôts publics non forkés, calendrier de contributions.
"""
import base64
import datetime as dt
import functools
import json
import os
import subprocess
import urllib.request
from xml.sax.saxutils import escape

QUERY = """
query($login: String!) {
  user(login: $login) {
    login name location createdAt
    followers { totalCount }
    repositories(first: 100, ownerAffiliations: OWNER, privacy: PUBLIC, isFork: false,
                 orderBy: {field: PUSHED_AT, direction: DESC}) {
      totalCount
      nodes {
        name description pushedAt stargazerCount isArchived url
        primaryLanguage { name color }
        languages(first: 10, orderBy: {field: SIZE, direction: DESC}) { edges { size node { name color } } }
      }
    }
    contributionsCollection {
      totalPullRequestContributions
      contributionCalendar { totalContributions weeks { contributionDays { date contributionCount } } }
    }
  }
}"""


def graphql(query, variables):
    token = os.environ.get("GITHUB_TOKEN")
    if not token:   # en local : la CLI gh, déjà authentifiée
        args = ["gh", "api", "graphql", "-f", f"query={query}"]
        for k, v in variables.items():
            args += ["-F", f"{k}={v}"]
        return json.loads(subprocess.run(args, check=True, capture_output=True, text=True).stdout)["data"]
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query, "variables": variables}).encode(),
        headers={"Authorization": f"bearer {token}", "User-Agent": "profile-generators"},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        body = json.load(r)
    if "errors" in body:
        raise SystemExit(f"GraphQL : {body['errors']}")
    return body["data"]


@functools.lru_cache(maxsize=None)


def profile(login):
    """Profil, dépôts publics, calendrier et quelques chiffres dérivés."""
    u = graphql(QUERY, {"login": login})["user"]
    repos = [r for r in u["repositories"]["nodes"] if r["name"] != login]
    cal = u["contributionsCollection"]["contributionCalendar"]
    days = [(d["date"], d["contributionCount"]) for w in cal["weeks"] for d in w["contributionDays"]]
    sizes, colors = {}, {}
    for r in repos:
        for e in r["languages"]["edges"]:
            n = e["node"]["name"]
            sizes[n] = sizes.get(n, 0) + e["size"]
            colors[n] = e["node"]["color"] or "#8b949e"
    total = sum(sizes.values()) or 1
    langs = [(n, s / total, colors[n]) for n, s in sorted(sizes.items(), key=lambda kv: -kv[1])]
    # Séries : on ignore aujourd'hui s'il est encore vide.
    counts = [c for _, c in days]
    if counts and counts[-1] == 0:
        counts = counts[:-1]
    current = 0
    for c in reversed(counts):
        if not c:
            break
        current += 1
    longest = run = 0
    for c in counts:
        run = run + 1 if c else 0
        longest = max(longest, run)
    created = dt.datetime.fromisoformat(u["createdAt"].replace("Z", "+00:00"))
    return {
        "login": u["login"], "name": u["name"] or u["login"], "location": u["location"] or "France",
        "years": (dt.datetime.now(dt.timezone.utc) - created).days // 365,
        "followers": u["followers"]["totalCount"], "public_repos": u["repositories"]["totalCount"],
        "stars": sum(r["stargazerCount"] for r in repos), "repos": repos,
        "contributions": cal["totalContributions"], "prs": u["contributionsCollection"]["totalPullRequestContributions"],
        "days": days, "streak": current, "longest": longest, "langs": langs,
    }


@functools.lru_cache(maxsize=None)


def icon(name):
    """Icône skillicons.dev en data URI, pour l'intégrer dans un SVG servi en <img>."""
    req = urllib.request.Request(f"https://skillicons.dev/icons?i={name}", headers={"User-Agent": "profile-generators"})
    with urllib.request.urlopen(req, timeout=30) as r:
        data = r.read()
    return "data:image/svg+xml;base64," + base64.b64encode(data).decode()


def fr(n):
    return f"{n:,}".replace(",", "\u202f")


def esc(s):
    return escape(str(s))


def level(n, peak):
    return 0 if n == 0 else 1 + min(3, int(3.999 * n / max(peak, 1)))


def rest(path):
    token = os.environ.get("GITHUB_TOKEN")
    if not token:
        return json.loads(subprocess.run(["gh", "api", path], check=True, capture_output=True, text=True).stdout)
    req = urllib.request.Request(f"https://api.github.com/{path}", headers={"Authorization": f"bearer {token}", "User-Agent": "profile-generators"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def ago(iso):
    d = (dt.datetime.now(dt.timezone.utc) - dt.datetime.fromisoformat(iso.replace("Z", "+00:00"))).days
    return "today" if d == 0 else f"{d} d ago"


def activity_data(user):
    since = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=14)).strftime("%Y-%m-%dT00:00:00Z")
    out = []
    for r in rest(f"users/{user}/repos?sort=pushed&per_page=10&type=owner"):
        if r["fork"] or r["archived"] or r["name"] == user:
            continue
        commits = rest(f"repos/{user}/{r['name']}/commits?since={since}&per_page=100")
        days = [0] * 14
        today = dt.datetime.now(dt.timezone.utc).date()
        for c in commits:
            d = dt.datetime.fromisoformat(c["commit"]["author"]["date"].replace("Z", "+00:00")).date()
            k = 13 - (today - d).days
            if 0 <= k < 14:
                days[k] += 1
        msg = next((c["commit"]["message"].splitlines()[0] for c in commits if not c["commit"]["message"].startswith("Merge ")), "")
        out.append({"name": r["name"], "lang": r.get("language") or "—", "days": days, "total": sum(days),
                    "msg": msg, "when": ago(r["pushed_at"])})
        if len(out) == 3:
            break
    return out
