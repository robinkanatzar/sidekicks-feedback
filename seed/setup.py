#!/usr/bin/env python3
"""Create the public ideas board on GitHub and seed it. Safe to run again: it skips what already exists.

Run from the repository root, signed in with `gh auth login`:
    python3 seed/setup.py            # everything
    python3 seed/setup.py --dry-run  # show what it would do
"""
import json
import pathlib
import subprocess
import sys
import time

OWNER, NAME = "robinkanatzar", "sidekicks-feedback"
REPO = f"{OWNER}/{NAME}"
DESCRIPTION = "Ideas and votes for the Accessibility Sidekicks: tell me what they should do next."
HOMEPAGE = "https://zerotoaccessible.com/ai/"
ROOT = pathlib.Path(__file__).resolve().parent.parent
DRY = "--dry-run" in sys.argv


def gh(*args, check=True):
    """Run gh. Callers check DRY before anything that changes GitHub."""
    out = subprocess.run(["gh", *args], capture_output=True, text=True)
    if check and out.returncode != 0:
        sys.exit(f"gh {' '.join(args[:3])} failed:\n{out.stderr}")
    return out.stdout


def graphql(query, **variables):
    args = ["api", "graphql", "-f", f"query={query}"]
    for key, value in variables.items():
        args += ["-F" if isinstance(value, (int, bool)) else "-f", f"{key}={value}"]
    return json.loads(gh(*args))["data"]


def repo_exists():
    return subprocess.run(["gh", "repo", "view", REPO], capture_output=True).returncode == 0


def create_repo():
    if repo_exists():
        print(f"{REPO} already exists")
        return
    if DRY:
        print(f"would create public repo {REPO} and push {ROOT}")
        return
    subprocess.run(["git", "init", "-b", "main"], cwd=ROOT, check=True)
    subprocess.run(["git", "add", "-A"], cwd=ROOT, check=True)
    subprocess.run(["git", "commit", "-m", "Ideas board for the Accessibility Sidekicks", "-m", "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"], cwd=ROOT, check=True)
    gh("repo", "create", REPO, "--public", "--description", DESCRIPTION, "--homepage", HOMEPAGE,
       "--source", str(ROOT), "--push")


def configure_repo():
    if DRY:
        print("would turn on Discussions and turn off Issues, Projects and the wiki")
        return
    gh("repo", "edit", REPO, "--enable-discussions", "--enable-issues=false", "--enable-projects=false",
       "--enable-wiki=false")


def sync_labels():
    wanted = json.loads((ROOT / "seed" / "labels.json").read_text())
    existing = {l["name"] for l in json.loads(gh("label", "list", "--repo", REPO, "--json", "name", "--limit", "100") or "[]")} if repo_exists() else set()
    for label in wanted:
        if DRY:
            print(f"would create label {label['name']}")
            continue
        gh("label", "create", label["name"], "--repo", REPO, "--color", label["color"],
           "--description", label["description"], "--force")
    for name in existing - {l["name"] for l in wanted}:  # GitHub's defaults (bug, wontfix…) don't fit a board
        if DRY:
            print(f"would delete default label {name}")
        else:
            gh("label", "delete", name, "--repo", REPO, "--yes")


def seed_discussions():
    if DRY and not repo_exists():
        for idea in json.loads((ROOT / "seed" / "ideas.json").read_text()):
            print(f"would post in {idea['category']}: {idea['title']} {idea['labels']}")
        return
    query = """query($owner:String!,$name:String!){repository(owner:$owner,name:$name){id
      discussionCategories(first:25){nodes{id name}} labels(first:100){nodes{id name}}
      discussions(first:100){nodes{title}}}}"""
    for attempt in range(10):  # categories appear a moment after Discussions is turned on
        repo = graphql(query, owner=OWNER, name=NAME)["repository"]
        categories = {c["name"]: c["id"] for c in repo["discussionCategories"]["nodes"]}
        if "Ideas" in categories and "Announcements" in categories:
            break
        time.sleep(3)
    else:
        sys.exit("No Ideas or Announcements category. Open the repo's Discussions tab once, then run this again.")
    labels = {l["name"]: l["id"] for l in repo["labels"]["nodes"]}
    posted = {d["title"] for d in repo["discussions"]["nodes"]}
    for idea in json.loads((ROOT / "seed" / "ideas.json").read_text()):
        if idea["title"] in posted:
            print(f"already posted: {idea['title']}")
            continue
        if DRY:
            print(f"would post in {idea['category']}: {idea['title']} {idea['labels']}")
            continue
        created = graphql(
            """mutation($repo:ID!,$cat:ID!,$title:String!,$body:String!){createDiscussion(input:
            {repositoryId:$repo,categoryId:$cat,title:$title,body:$body}){discussion{id url}}}""",
            repo=repo["id"], cat=categories[idea["category"]], title=idea["title"], body=idea["body"],
        )["createDiscussion"]["discussion"]
        if idea["labels"]:
            ids = json.dumps([labels[n] for n in idea["labels"]])
            gh("api", "graphql", "-f",
               f'query=mutation{{addLabelsToLabelable(input:{{labelableId:"{created["id"]}",labelIds:{ids}}}){{clientMutationId}}}}')
        print(f"posted: {created['url']}")


if __name__ == "__main__":
    create_repo()
    configure_repo()
    sync_labels()
    seed_discussions()
    print(f"\nDone. Pin 'How this board works' by hand: https://github.com/{REPO}/discussions")
