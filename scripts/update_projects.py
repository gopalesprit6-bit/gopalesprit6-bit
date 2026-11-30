import json
import os
import re
import urllib.request

USERNAME = os.environ.get("PROFILE_USERNAME", "gopalesprit6-bit")
TOKEN = os.environ.get("PROJECTS_TOKEN", "") or os.environ.get("GITHUB_TOKEN", "")
HAS_PAT = bool(os.environ.get("PROJECTS_TOKEN", ""))
README = "README.md"
START = "<!-- AUTO-PROJECTS:START -->"
END = "<!-- AUTO-PROJECTS:END -->"

EMOJI_BY_LANGUAGE = {
    "Python": "🐍",
    "JavaScript": "🟨",
    "TypeScript": "🟦",
    "HTML": "🌐",
    "CSS": "🎨",
    "Java": "☕",
    "C": "🔵",
    "C++": "🔵",
}


def fetch_repos():
    if HAS_PAT:
        # Personal token: sees every repo, public and private
        url = "https://api.github.com/user/repos?visibility=all&per_page=100&sort=pushed"
    else:
        url = f"https://api.github.com/users/{USERNAME}/repos?per_page=100&sort=pushed"
    req = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json"})
    if TOKEN:
        req.add_header("Authorization", f"Bearer {TOKEN}")
    with urllib.request.urlopen(req) as resp:
        return json.load(resp)


def row_for(repo):
    name = repo["name"]
    desc = (repo.get("description") or "A project I am building and learning from.").strip()
    desc = desc.replace("|", "-")
    lang = repo.get("language") or "—"
    emoji = EMOJI_BY_LANGUAGE.get(repo.get("language") or "", "📦")
    text = (name + " " + desc).lower()
    if "security" in text or "owasp" in text:
        emoji = "🛡️"
    if repo.get("private"):
        # Private repos are listed by name only - no link, it would not open for visitors
        return f"| 🔒 **{name}** | {desc} | {lang} · Private |"
    return f"| {emoji} **[{name}]({repo['html_url']})** | {desc} | {lang} |"


def main():
    repos = fetch_repos()
    rows = []
    for repo in repos:
        if repo["name"] == USERNAME:
            continue  # the profile repo itself
        if repo.get("fork"):
            continue
        rows.append(row_for(repo))

    block = START + "\n" + "\n".join(rows) + "\n" + END

    with open(README, encoding="utf-8") as f:
        content = f.read()

    pattern = re.compile(re.escape(START) + r".*?" + re.escape(END), re.DOTALL)
    if not pattern.search(content):
        raise SystemExit("AUTO-PROJECTS markers not found in README.md")

    updated = pattern.sub(block, content, count=1)
    if updated != content:
        with open(README, "w", encoding="utf-8") as f:
            f.write(updated)
        print(f"README updated with {len(rows)} project(s).")
    else:
        print("No changes.")


if __name__ == "__main__":
    main()
