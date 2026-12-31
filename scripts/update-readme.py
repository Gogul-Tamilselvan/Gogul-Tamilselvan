import urllib.request
import urllib.parse
import json
import re
import os

USERNAME = "gogul-tamilselvan"
SKIN = "blueprint-cad"
BASE_URL = "https://www.gitskins.com/api/section/skin-card"

repos = []
page = 1

while True:
    url = (
        f"https://api.github.com/users/{USERNAME}/repos"
        f"?type=owner&sort=updated&per_page=100&page={page}"
    )

    headers = {
        "User-Agent": USERNAME,
        "Accept": "application/vnd.github+json"
    }

    token = os.getenv("GITHUB_TOKEN")

    if token:
        headers["Authorization"] = f"Bearer {token}"

    request = urllib.request.Request(url, headers=headers)

    with urllib.request.urlopen(request) as response:
        data = json.load(response)

    if not data:
        break

    repos.extend(data)
    page += 1

repos = [
    repo for repo in repos
    if not repo["private"]
    and repo["name"].lower() != USERNAME.lower()
]

cards = []

for index, repo in enumerate(repos):
    name = repo["name"]
    encoded_name = urllib.parse.quote(name)
    repo_url = repo["html_url"]

    base = (
        f"{BASE_URL}?username={USERNAME}"
        f"&amp;skin={SKIN}"
        f"&amp;i={index}"
        f"&amp;r={encoded_name}"
    )

    card = f"""
<a href="{repo_url}">
  <picture>
    <source media="(prefers-color-scheme: dark)"
      srcset="{base}&amp;mode=dark">
    <img src="{base}&amp;mode=light"
      alt="{name}" width="49%">
  </picture>
</a>
"""

    cards.append(card.strip())

rows = []

for i in range(0, len(cards), 2):
    row = "&nbsp;".join(cards[i:i + 2])
    rows.append(f'<p align="center">\n{row}\n</p>')

content = "\n\n".join(rows)

with open("README.md", "r", encoding="utf-8") as file:
    readme = file.read()

readme = re.sub(
    r"<!-- REPOS:START -->.*?<!-- REPOS:END -->",
    lambda _: (
        f"<!-- REPOS:START -->\n\n"
        f"{content}\n\n"
        f"<!-- REPOS:END -->"
    ),
    readme,
    flags=re.DOTALL
)

with open("README.md", "w", encoding="utf-8") as file:
    file.write(readme)

print(f"Updated {len(repos)} public repositories.")
