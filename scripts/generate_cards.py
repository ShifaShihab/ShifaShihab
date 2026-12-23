import html
import os
import urllib.request
import json

USERNAME = "ShifaShihab"
OUTPUT_DIR = "assets/cards"
os.makedirs(OUTPUT_DIR, exist_ok=True)

token = os.environ.get("GITHUB_TOKEN")

query = """
{
  user(login: "%s") {
    pinnedItems(first: 6, types: REPOSITORY) {
      nodes {
        ... on Repository {
          name
          description
          url
          primaryLanguage {
            name
          }
        }
      }
    }
  }
}
""" % USERNAME

req = urllib.request.Request(
    "https://api.github.com/graphql",
    data=json.dumps({"query": query}).encode("utf-8"),
    headers={
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
        "User-Agent": "GitHub-Actions-Retro-Cards",
    },
    method="POST",
)

with urllib.request.urlopen(req) as resp:
    data = json.loads(resp.read().decode())

nodes = data["data"]["user"]["pinnedItems"]["nodes"]

repos = [
    {
        "name": r["name"],
        "description": r["description"],
        "html_url": r["url"],
        "language": r["primaryLanguage"]["name"] if r["primaryLanguage"] else "Project",
    }
    for r in nodes
]


def make_svg(repo):
    name = html.escape(repo["name"])
    desc = repo["description"] or "No description added yet."
    # Wrap description simply across up to 2 lines
    words = desc.split()
    lines, cur = [], ""
    for w in words:
        if len(cur) + len(w) + 1 <= 46:
            cur = f"{cur} {w}".strip()
        else:
            lines.append(cur)
            cur = w
        if len(lines) == 2:
            break
    if cur and len(lines) < 2:
        lines.append(cur)
    line1 = html.escape(lines[0]) if len(lines) > 0 else ""
    line2 = html.escape(lines[1]) if len(lines) > 1 else ""
    lang = html.escape(repo["language"] or "Project")

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="420" height="170" viewBox="0 0 420 170">
  <defs>
    <pattern id="dots" width="8" height="8" patternUnits="userSpaceOnUse">
      <circle cx="2" cy="2" r="1" fill="#d0d0d0"/>
    </pattern>
  </defs>
  <!-- Hard retro drop shadow -->
  <rect x="6" y="6" width="410" height="160" fill="#000000"/>
  <!-- Main window body -->
  <rect x="0" y="0" width="410" height="160" fill="#ffffff" stroke="#000000" stroke-width="2.5"/>
  <!-- Top OS title bar -->
  <rect x="0" y="0" width="410" height="28" fill="#e5e5e5" stroke="#000000" stroke-width="2.5"/>
  <circle cx="16" cy="14" r="4" fill="#ffffff" stroke="#000000" stroke-width="2"/>
  <circle cx="30" cy="14" r="4" fill="#ffffff" stroke="#000000" stroke-width="2"/>
  <text x="205" y="18" font-family="monospace" font-size="11" font-weight="bold" text-anchor="middle" fill="#000000">{name}.repo</text>
  <!-- Subtle halftone strip -->
  <rect x="1.5" y="29.5" width="407" height="18" fill="url(#dots)"/>
  <!-- Repo Title -->
  <text x="18" y="72" font-family="sans-serif" font-size="20" font-weight="bold" fill="#000000">{name}</text>
  <!-- Description -->
  <text x="18" y="96" font-family="monospace" font-size="11.5" fill="#222222">{line1}</text>
  <text x="18" y="114" font-family="monospace" font-size="11.5" fill="#222222">{line2}</text>
  <!-- Retro button + language tag -->
  <rect x="18" y="128" width="96" height="22" fill="#d9d9d9" stroke="#000000" stroke-width="2"/>
  <text x="66" y="143" font-family="sans-serif" font-size="10.5" font-weight="bold" text-anchor="middle" fill="#000000">View repo</text>
  <text x="392" y="143" font-family="monospace" font-size="11" text-anchor="end" fill="#444444">[{lang}]</text>
</svg>'''

# Build SVG cards & auto-generate the README grid
cards_html = []
for repo in repos:
    filename = f"{repo['name']}.svg"
    with open(os.path.join(OUTPUT_DIR, filename), "w", encoding="utf-8") as f:
        f.write(make_svg(repo))
    cards_html.append(
        f'  <a href="{repo["html_url"]}"><img src="{OUTPUT_DIR}/{filename}" width="48%" alt="{html.escape(repo["name"])}" /></a>'
    )

# Inject the grid between markers in README.md
with open("README.md", "r", encoding="utf-8") as f:
    readme = f.read()

start_marker = "<!-- REPO-CARDS:START -->"
end_marker = "<!-- REPO-CARDS:END -->"
block = f"{start_marker}\n<p align=\"center\">\n" + "\n".join(cards_html) + f"\n</p>\n{end_marker}"

if start_marker in readme and end_marker in readme:
    before = readme.split(start_marker)[0]
    after = readme.split(end_marker)[1]
    updated = before + block + after
else:
    updated = readme + "\n\n" + block

with open("README.md", "w", encoding="utf-8") as f:
    f.write(updated)
