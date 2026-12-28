"""Collect the numbers for the panel from GitHub's GraphQL API and write data.json."""
import datetime as dt
import json
import os
import sys
import urllib.request

LOGIN = os.environ.get("LOGIN", "esmaesss")
TOKEN = os.environ.get("METRICS_TOKEN") or os.environ["GITHUB_TOKEN"]


def gql(query, **variables):
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        json.dumps({"query": query, "variables": variables}).encode(),
        {"Authorization": f"bearer {TOKEN}", "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as r:
        d = json.load(r)
    if d.get("errors"):
        sys.exit(f"GitHub API error: {d['errors']}")
    return d["data"]


def streaks(days):
    """days: [(iso date, count)] in order. Today only counts once something has happened."""
    longest = run = 0
    for _, c in days:
        run = run + 1 if c else 0
        longest = max(longest, run)
    tail = days[:-1] if days and not days[-1][1] else days
    current = 0
    for _, c in reversed(tail):
        if not c:
            break
        current += 1
    return current, longest


def language_shares(repos):
    """Average each repository's own mix, so one huge file cannot dominate. Notebooks are skipped:
    their size is mostly saved output."""
    total, n = {}, 0
    for r in repos:
        e = [(x["node"]["name"], x["size"]) for x in r["languages"]["edges"] if x["node"]["name"] != "Jupyter Notebook"]
        s = sum(v for _, v in e)
        if s:
            n += 1
            for k, v in e:
                total[k] = total.get(k, 0) + v / s
    return sorted(((k, v / n) for k, v in total.items()), key=lambda t: -t[1]) if n else []


def main(out):
    u = gql("""query($l:String!){user(login:$l){createdAt contributionsCollection{contributionYears}
        repositories(first:100,ownerAffiliations:OWNER,privacy:PUBLIC){totalCount
          nodes{name isFork primaryLanguage{name} defaultBranchRef{target{... on Commit{history{totalCount}}}} languages(first:12,orderBy:{field:SIZE,direction:DESC}){edges{size node{name}}}}}}}""", l=LOGIN)["user"]
    now = dt.datetime.now(dt.timezone.utc)
    today = now.date().isoformat()
    days, commits = {}, 0
    for y in sorted(u["contributionsCollection"]["contributionYears"]):
        end = min(dt.datetime(y, 12, 31, 23, 59, 59, tzinfo=dt.timezone.utc), now)
        c = gql("""query($l:String!,$a:DateTime!,$b:DateTime!){user(login:$l){contributionsCollection(from:$a,to:$b){
            totalCommitContributions contributionCalendar{weeks{contributionDays{date contributionCount}}}}}}""",
                l=LOGIN, a=f"{y}-01-01T00:00:00Z", b=end.strftime("%Y-%m-%dT%H:%M:%SZ"))["user"]["contributionsCollection"]
        commits += c["totalCommitContributions"]
        for w in c["contributionCalendar"]["weeks"]:
            for d in w["contributionDays"]:
                if d["date"] <= today:
                    days[d["date"]] = d["contributionCount"]
    first = min(days, default=today)
    d0 = dt.date.fromisoformat(first)
    series = [((d0 + dt.timedelta(i)).isoformat(), 0) for i in range((dt.date.fromisoformat(today) - d0).days + 1)]
    series = [(d, days.get(d, 0)) for d, _ in series]
    current, longest = streaks(series)
    start = dt.date.fromisoformat(today) - dt.timedelta(364)
    year = [((start + dt.timedelta(i)).isoformat(), days.get((start + dt.timedelta(i)).isoformat(), 0)) for i in range(365)]
    data = {
        "updated": today, "current": current, "longest": longest, "commits": commits,
        "repos": u["repositories"]["totalCount"], "contributions": sum(c for _, c in year),
        "active": sum(1 for _, c in year if c), "year": year,
        "repo_list": [{"name": r["name"], "lang": (r["primaryLanguage"] or {}).get("name"),
                       "commits": 0 if r["isFork"] or not r["defaultBranchRef"] else r["defaultBranchRef"]["target"]["history"]["totalCount"]}
                      for r in u["repositories"]["nodes"]],
        "languages": language_shares([r for r in u["repositories"]["nodes"] if not r["isFork"]])[:5],
    }
    json.dump(data, open(out, "w"))
    print({k: v for k, v in data.items() if k not in ("year", "repo_list")})


if __name__ == "__main__":
    main(sys.argv[1])
