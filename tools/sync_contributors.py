"""Generate the public contributor roster from accepted GitHub PR metadata.

Only human PR authors with merged PRs into this repository's main branch are
included, plus the project founder. No private API data, PR bodies or raw titles
are published. Run after a trusted main-branch push, never on fork PR code.
"""
import argparse
import json
import re
from pathlib import Path
from tempfile import NamedTemporaryFile
from zipfile import ZipFile

REPO = "kelaocai/tiantan"
FOUNDER_ID = 3643401
DATA = "contributors-data.js"
LOGIN = re.compile(r"[A-Za-z0-9](?:[A-Za-z0-9-]{0,38})\Z")
MARKER = b"// Generated from merged PR metadata by tools/sync_contributors.py.\n"


def roster(pages, overrides):
    if not isinstance(pages, list) or not all(isinstance(page, list) for page in pages):
        raise ValueError("Expected paginated GitHub API array")
    manual = {x["id"]: x for x in overrides}
    if len(manual) != len(overrides) or FOUNDER_ID not in manual:
        raise ValueError("Invalid curated contributor IDs")
    accepted = {}
    seen = set()
    for page in pages:
        for pr in page:
            base = pr.get("base") or {}
            user = pr.get("user") or {}
            number = pr.get("number")
            merged = pr.get("merged_at")
            uid = user.get("id")
            login = user.get("login")
            if (not isinstance(merged, str) or not merged or base.get("ref") != "main"
                    or (base.get("repo") or {}).get("full_name", "").lower() != REPO
                    or user.get("type") != "User" or type(uid) is not int or uid <= 0
                    or not isinstance(login, str) or not LOGIN.fullmatch(login)
                    or type(number) is not int or number <= 0):
                continue
            if number in seen:
                continue
            seen.add(number)
            item = accepted.setdefault(uid, {"first": merged, "latest": (merged, number), "login": login, "prs": []})
            item["first"] = min(item["first"], merged)
            if (merged, number) >= item["latest"]:
                item["latest"] = (merged, number)
                item["login"] = login
            item["prs"].append(number)
    # Refuse to silently replace the roster on incomplete API results.
    if not accepted or any(uid != FOUNDER_ID and uid not in accepted for uid in manual):
        raise ValueError("Merged PR response is missing previously confirmed contributors")
    order = [x["id"] for x in overrides if x["id"] == FOUNDER_ID or x["id"] in accepted]
    order += sorted(set(accepted) - set(order), key=lambda uid: (accepted[uid]["first"], uid))
    result = []
    for uid in order:
        manual_row = manual.get(uid)
        actual = accepted.get(uid, {})
        login = actual.get("login", manual_row["login"] if manual_row else "")
        prs = sorted(actual.get("prs", []))
        if manual_row:
            # If the GitHub account changes its login, its stable ID still gets credit.
            name = manual_row["name"] if manual_row["name"] != manual_row["login"] else login
            role, detail = manual_row["role"], manual_row["detail"]
        else:
            name = login
            role = ["项目共建", "Project contributor"]
            detail = [f"已有 {len(prs)} 项 PR 被项目采纳。", f"{len(prs)} pull request(s) accepted into the project."]
        result.append(dict(login=login, name=name, id=uid, role=role, detail=detail, prs=prs))
    if len({x["login"].lower() for x in result}) != len(result):
        raise ValueError("Duplicate GitHub login")
    return result


def render(rows):
    # Data-only JavaScript, JSON encoded (including Unicode). The viewer uses textContent.
    payload = json.dumps(rows, ensure_ascii=True, indent=2, allow_nan=False)
    return MARKER + ("(() => {\n  const data = " + payload + ";\n"
                    '  if (typeof module !== "undefined" && module.exports) module.exports = data;\n'
                    '  else window.TIANTAN_CONTRIBUTORS = data;\n})();\n').encode("ascii")


def seed(source, payload):
    for directory in ("docs/atlas", "docs/daylight"):
        (source / directory / DATA).write_bytes(payload)


def accepted_keys(payload):
    text = payload.decode("ascii")
    if not payload.startswith(MARKER) or "  const data = " not in text:
        raise ValueError("Invalid generated roster")
    data, _ = json.JSONDecoder().raw_decode(text.split("  const data = ", 1)[1])
    return {(entry["id"], number) for entry in data for number in entry["prs"]}


def publish(pages, payload):
    """Only update roster copies + offline ZIP, preserving other page content."""
    targets = [pages / DATA, pages / "daylight" / DATA]
    if not all(p.is_file() and not p.is_symlink() and p.read_bytes().startswith(MARKER) for p in targets):
        raise ValueError("Pages must first be initialized with the roster loader")
    archive = pages / "tiantan-atlas.zip"
    with ZipFile(archive) as z:
        if z.namelist().count(DATA) != 1 or not z.read(DATA).startswith(MARKER):
            raise ValueError("Offline atlas is missing the roster loader data")
        previous = z.read(DATA)
    new_keys = accepted_keys(payload)
    for old_payload in [previous, *(p.read_bytes() for p in targets)]:
        if not accepted_keys(old_payload).issubset(new_keys):
            raise ValueError("Existing accepted credits are missing; refusing incomplete or destructive update")
    if all(p.read_bytes() == payload for p in targets) and previous == payload:
        return False
    with NamedTemporaryFile(dir=pages, suffix=".zip", delete=False) as temp:
        tmp = Path(temp.name)
    try:
        with ZipFile(archive) as old, ZipFile(tmp, "w") as out:
            for info in old.infolist():
                out.writestr(info, payload if info.filename == DATA else old.read(info))
        with ZipFile(tmp) as check:
            if check.testzip() is not None or check.read(DATA) != payload:
                raise ValueError("Offline ZIP verification failed")
        tmp.replace(archive)
        for path in targets:
            path.write_bytes(payload)
    finally:
        tmp.unlink(missing_ok=True)
    return True


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, type=Path, help="gh api --paginate --slurp output")
    parser.add_argument("--overrides", type=Path, default=Path(__file__).with_name("contributor_overrides.json"))
    target = parser.add_mutually_exclusive_group(required=True)
    target.add_argument("--source", type=Path, help="Refresh the checked-in offline seed")
    target.add_argument("--pages", type=Path, help="Update the existing Pages worktree")
    args = parser.parse_args()
    rows = roster(json.loads(args.input.read_text()), json.loads(args.overrides.read_text()))
    payload = render(rows)
    if args.source:
        seed(args.source, payload)
    else:
        publish(args.pages, payload)
    print(f"Verified {len(rows)} human contributors; {sum(len(row['prs']) for row in rows)} merged PRs")


if __name__ == "__main__":
    main()
