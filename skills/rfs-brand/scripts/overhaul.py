#!/usr/bin/env python3
"""Track one RFS overhaul per Git checkout. No commit, publish or release actions."""
import argparse
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "references" / "repository-overhaul.md"
SCOPES = ("local", "publish", "release")
STATES = ("pass", "na", "blocked", "open")
FILE_REVIEW = """# Public file decisions

Use public-files.md to review the complete index and potential additions.
Group related paths that serve the same purpose. Account for flags and identical copies.
Keep these notes private. Record a path instead of copying any sensitive data.

| Path or group | Audience and purpose | Source, Pages or package | Keep, local only or exclude | Evidence and retest |
|---|---|---|---|---|

"""
INTERACTIONS = """# Product and interaction inventory

Add a row for each screen, command, control and deliverable. Repeat for different results
by platform, theme, viewport, input method or motion setting. Link local proof and retests.
Keep private data out of this file. Use the runner to record the matching checklist result.

| Check | Surface or control | Environment | Action and state | Expected | Observed | Proof and retest |
|---|---|---|---|---|---|---|
"""
INVENTORY = FILE_REVIEW + INTERACTIONS
# Core checks require an observation even on a library or docs-only repository.
REQUIRED = set("A01 A02 A03 A04 A05 A06 B01 D01 F01 F02 F03 F05 G01 G02 G03 G04 G05 G06 H01 H02 H03 H04 H07 H09 I01 I02 I03 I06 I07 J01 J02".split())


def checklist(scope):
    items = {}
    section = ""
    for line in SOURCE.read_text(encoding="utf-8").splitlines():
        if re.match(r"^## \d\d · ", line):
            section = line[3:]
        if not line.startswith("- [ ] "):
            continue
        match = re.fullmatch(r"- \[ \] \*\*([A-Z]\d\d)\*\* (.+)", line)
        if not match or not section or match[1] in items:
            raise ValueError(f"Invalid checklist entry {line}")
        key, text = match.groups()
        if (key.startswith("I") and scope != "release") or (key.startswith("H") and scope == "local"):
            continue
        items[key] = {"section": section, "task": text}
    if "J02" not in items:
        raise ValueError("Missing final review in checklist")
    return items


def git(repo, *args, optional=False):
    proc = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, check=False)
    if proc.returncode and not optional:
        raise ValueError(f"Cannot run git {args[0]} in {repo}. Use the root of a Git checkout.")
    return proc.stdout.decode("utf-8", "surrogateescape").rstrip("\n") if proc.returncode == 0 else ""


def review_reason(path):
    """Suggest a purpose check. A filename alone never proves a file is unnecessary."""
    *folders, name = path.lower().split("/")
    if name in {"agents.md", "agents.override.md"}:
        return "Keep this file local. Untrack it, add an ignore rule and check contributor links."
    if name in {"claude.md", "gemini.md", ".cursorrules"} or {".codex", ".claude", ".agents"}.intersection(folders):
        return "Confirm these instructions are intended for contributors."
    if name in {".gitlab-ci.yml", ".travis.yml", "appveyor.yml"} or ".circleci" in folders:
        return "Confirm the alternate CI or deployment target is supported."
    if name.startswith("brand_review.") or name.startswith("brand-review."):
        return "Check whether this is a reproducible test or a one-off review file."
    if (name == ".env" or name.startswith(".env.") and not name.endswith((".example", ".sample", ".template"))
            or name.endswith((".pfx", ".p12", ".key"))):
        return "Check privately for machine settings or sensitive material."
    if {".idea", ".vscode", ".venv", "__pycache__", "node_modules", "target", ".cache"}.intersection(folders):
        return "Check for local editor state, dependencies or build output."
    if name in {".ds_store", "thumbs.db", "desktop.ini"} or name.endswith(("~", ".log", ".tmp", ".bak", ".swp", ".pyc")):
        return "Check for local state or temporary output."
    return ""


def public_files(repo):
    """Inspect Git paths and object IDs without reading files into the report."""
    def names(*args):
        return sorted(set(git(repo, *args, "-z").split("\0")) - {""})

    index = git(repo, "ls-files", "--stage", "-z")
    paths, blobs = set(), {}
    for entry in index.split("\0"):
        if not entry:
            continue
        meta, path = entry.split("\t", 1)
        mode, oid, stage = meta.split()
        paths.add(path)
        if stage == "0" and mode.startswith("100"):
            blobs.setdefault(oid, []).append(path)
    tracked = sorted(paths)
    duplicates = [group for group in blobs.values() if len(group) > 1]
    ignored = set(names("ls-files", "--cached", "--ignored", "--exclude-standard"))
    missing = set(names("ls-files", "--deleted"))
    untracked = names("ls-files", "--others", "--exclude-standard")
    removed = names("diff", "--cached", "--no-renames", "--diff-filter=D", "--name-only")
    flags = {}
    for path in tracked + untracked:
        reasons = [review_reason(path)]
        if path in ignored:
            reasons.append("Tracked despite an ignore rule.")
        if path in missing:
            reasons.append("Missing locally but still in the index.")
        if any(reasons):
            flags[path] = " ".join(filter(None, reasons))
    fingerprint = hashlib.sha256(json.dumps([index, untracked, flags]).encode()).hexdigest()
    return dict(tracked=tracked, untracked=untracked, staged_removals=removed, flags=flags,
                duplicate_groups=duplicates, fingerprint=fingerprint)


def public_markdown(files):
    lines = ["# Public file review", "",
             "Generated from local Git. Review every path, including unflagged files.",
             "Record decisions in [the private inventory](inventory.md). Check deployment and package contents separately.",
             "", f'## Identical file groups in the index · {len(files["duplicate_groups"])}', "",
             "Confirm a consumer for each copy. Files at different paths can serve distinct purposes.", ""]
    for number, group in enumerate(files["duplicate_groups"], start=1):
        lines.extend(f"    {number}  " + json.dumps(path, ensure_ascii=False) for path in group)
    for title, key in (("Git index including staged additions", "tracked"),
                       ("Staged removals", "staged_removals"),
                       ("Untracked and eligible to add", "untracked")):
        lines.extend(["", f"## {title} · {len(files[key])}", ""])
        for path in files[key]:
            reason = files["flags"].get(path)
            lines.append("    " + json.dumps(path, ensure_ascii=False) + ("  [!] " + reason if reason else ""))
    return "\n".join(lines) + "\n"


def snapshot(repo, head):
    """Tie final sign-off to HEAD and local changes, including edits within a dirty file."""
    digest = hashlib.sha256(head.encode())
    digest.update(git(repo, "ls-files", "--stage", "-z").encode("utf-8", "surrogateescape"))
    paths = git(repo, "ls-files", "-z", "--modified", "--others", "--exclude-standard")
    if head:
        paths += git(repo, "diff", "--cached", "--name-only", "-z", head, "--")
    for name in sorted(set(paths.split("\0")) - {""}):
        path = repo / name
        digest.update(os.fsencode(name) + b"\0")
        if path.is_symlink():
            digest.update(os.fsencode(os.readlink(path)))
        elif path.is_file():
            with path.open("rb") as handle:
                for chunk in iter(lambda: handle.read(1024 * 1024), b""):
                    digest.update(chunk)
        else:
            digest.update(b"<missing or submodule>")
    return digest.hexdigest()


def validate_identity(repo):
    issues = []
    owner = "Real-Fruit-Snacks"
    fetch = git(repo, "remote", "get-url", "origin", optional=True)
    push = git(repo, "remote", "get-url", "--push", "--all", "origin", optional=True)
    remote = re.compile(r"(?:https://github\.com/|git@github\.com:|ssh://git@github\.com/)Real-Fruit-Snacks/([\w.-]+?)(?:\.git)?", re.I)
    source, target = remote.fullmatch(fetch), remote.fullmatch(push)
    if not source or not target or source[1].lower() != target[1].lower():
        return ["Check origin. Expected one matching RFS fetch and push destination."]
    for field in ("GIT_AUTHOR_IDENT", "GIT_COMMITTER_IDENT"):
        ident = git(repo, "var", field, optional=True)
        if not ident.startswith(f"{owner} <87195021+{owner}@users.noreply.github.com> "):
            issues.append(f"Check {field} against the maintainer's RFS Git identity.")
    try:
        response = subprocess.run(["gh", "api", "--hostname", "github.com", "user", "--jq", ".login"],
                                  capture_output=True, text=True, timeout=20, check=False)
        if response.returncode or response.stdout.strip() != owner:
            issues.append("The active GitHub CLI account must be Real-Fruit-Snacks.")
    except (OSError, subprocess.TimeoutExpired):
        issues.append("Could not verify the active GitHub CLI account.")
    return issues


def check_published_tree(repo, head):
    """Compare complete trees after publishing. A successful merge may have a new commit ID."""
    if not head or git(repo, "diff", "--cached", "--name-only", "-z", "HEAD", "--"):
        return "H09 requires a committed file list. The index still differs from the reviewed revision."
    slug = git(repo, "remote", "get-url", "origin").rsplit("/", 1)[-1].removesuffix(".git")
    local = git(repo, "rev-parse", head + "^{tree}")
    try:
        response = subprocess.run(
            ["gh", "api", "--hostname", "github.com", f"repos/Real-Fruit-Snacks/{slug}/commits/HEAD",
             "--jq", ".commit.tree.sha"], capture_output=True, text=True, timeout=30, check=False,
        )
    except (OSError, subprocess.TimeoutExpired):
        return "H09 could not read the published default branch."
    if response.returncode or not response.stdout.strip():
        return "H09 could not read the published default branch."
    if response.stdout.strip() != local:
        return "H09 found a different file tree on the published default branch. Compare it with the reviewed source."
    return None


def audit(repo, online):
    issues = validate_identity(repo) if online else []
    args = [sys.executable, str(HERE / "verify-brand.py"), "--repo", str(repo), "--json"]
    if online and not issues:
        args.append("--github")
    run = subprocess.run(args, encoding="utf-8", capture_output=True, check=False)
    if run.returncode not in (0, 1) or not run.stdout.strip():
        raise ValueError("The bundled verifier could not run. Run verify-brand.py directly for diagnostics.")
    result = json.loads(run.stdout)
    result["errors"].extend(issues)
    if online and any("--github:" in warning for warning in result["warnings"]):
        result["errors"].append("Live metadata could not be verified.")
    result["ok"] = run.returncode == 0 and not result["errors"]
    result["github_checked"] = "--github" in args and not any("--github:" in w for w in result["warnings"])
    return result


def write_atomic(path, text):
    with tempfile.NamedTemporaryFile(dir=path.parent, mode="w", encoding="utf-8", newline="\n", delete=False) as f:
        f.write(text)
    try:
        os.replace(f.name, path)
    finally:
        Path(f.name).unlink(missing_ok=True)


def markdown(result):
    counts = result["counts"]
    lines = [f'# {result["repo"]} · {result["scope"]} review', "",
             f'Revision {result["head"] or "uncommitted"} · {result["updated"]}',
             f'{counts["pass"]} passed · {counts["na"]} inapplicable · {counts["blocked"]} blocked · {counts["open"]} open',
             "", "Scope verified." if result["ready"] else "Verification pending.",
             "", "[Public file review](public-files.md) · [Evidence inventory](inventory.md)",
             "", "Use --record to update this generated report.",
             "", "## Automated checks", ""]
    for field, prefix in (("errors", "x"), ("warnings", "!"), ("passed", "ok")):
        lines.extend(f"- [{prefix}] {msg}" for msg in result["audit"][field])
    section = None
    for key, row in result["items"].items():
        if row["section"] != section:
            section = row["section"]
            lines.extend(["", "## " + section, ""])
        mark = "x" if row["status"] in ("pass", "na") else " "
        lines.append(f'- [{mark}] **{key}** {row["task"]}')
        if row["note"]:
            lines.append(f'  - **{row["status"]}** · {row["note"]}')
    return "\n".join(lines) + "\n"


def review(args, parser):
    repo = args.repo.resolve()
    if Path(git(repo, "rev-parse", "--show-toplevel")).resolve() != repo:
        parser.error("Use the root of the target checkout.")
    folder = Path(git(repo, "rev-parse", "--absolute-git-dir")) / "rfs-overhaul"
    state = folder / "state.json"
    if args.preview and (args.record or args.new):
        parser.error("--preview is read-only")
    old = json.loads(state.read_text(encoding="utf-8")) if state.exists() and not args.new else {}
    scope = args.scope or old.get("scope", "local")
    if SCOPES.index(scope) < SCOPES.index(old.get("scope", "local")):
        parser.error("Use --new to archive the prior review before reducing scope.")
    items = checklist(scope)
    head = git(repo, "rev-parse", "--verify", "HEAD", optional=True)
    files = public_files(repo)
    changed_files = old.get("public_files", {}).get("fingerprint") != files["fingerprint"]
    changed_revision = old.get("head") != head
    archived = old.get("items", {})
    invalidated = []
    for key, row in items.items():
        prev = archived.get(key, {})
        row.update(status="open", note="")
        if prev.get("task") == row["task"] and prev.get("status") in STATES and prev.get("note", "").strip():
            row.update(status=prev["status"], note=prev["note"])
        elif prev.get("status") in ("pass", "na", "blocked"):
            invalidated.append(key)
        if old.get("scope") != scope and (key == "A01" or key.startswith(("H", "I", "J"))) and row["status"] in ("pass", "na"):
            row.update(status="open", note="Confirm this check again for the new delivery scope.")
            invalidated.append(key)
        # A verified release, deployment or download belongs to one revision.
        outdated_publication = key.startswith(("H", "I")) and (changed_files or changed_revision)
        if row["status"] in ("pass", "na") and ((key == "G06" and changed_files) or outdated_publication):
            row.update(status="open", note="File list or revision changed. Repeat the review.")
            invalidated.append(key)
    inventory = folder / "inventory.md"
    inventory_data = inventory.read_bytes() if inventory.exists() and not args.new else INVENTORY.encode()
    signed = old.get("snapshot")
    inventory_hash = hashlib.sha256(inventory_data).hexdigest()
    if signed and old.get("inventory_hash") != inventory_hash:
        invalidated.append("interaction inventory")
    if signed and (scope != old.get("scope") or invalidated or snapshot(repo, head) != signed):
        signed = None
        invalidated.append("source or scope")
    for key, status, note in args.record:
        note = " ".join(note.split())
        if key not in items or status not in STATES or not note:
            parser.error(f"Use an in-scope ID, pass/na/blocked/open and a nonempty observation for {key}.")
        if status == "na" and key in REQUIRED:
            parser.error(f"{key} requires a result. Record a blocker when it cannot be checked.")
        items[key].update(status=status, note=note)
        if key not in ("J01", "J02"):
            signed = None
    online = args.github or (args.check and scope != "local")
    result = audit(repo, online)
    if any(path.rsplit("/", 1)[-1].casefold() in {"agents.md", "agents.override.md"} for path in files["flags"]):
        items["G06"].update(status="blocked", note="Keep agent instructions local and recheck the Git index.")
    if args.check and scope != "local" and result["github_checked"]:
        problem = check_published_tree(repo, head)
        if problem:
            items["H09"].update(status="blocked", note=problem)
            result["errors"].append(problem)
            result["ok"] = False
        else:
            result["passed"].append("H09 confirmed the entire published file tree matches the reviewed revision.")
    if not result["ok"]:
        signed = None
    if any(k == "J01" for k, _, _ in args.record) and items["J01"]["status"] == "pass":
        if any(row["status"] in ("open", "blocked") for k, row in items.items() if k[0] != "J") or not result["ok"]:
            parser.error("Resolve open work, blockers and audit failures before J01.")
        evidence = inventory_data.decode("utf-8-sig").replace("\r\n", "\n")
        if not evidence.removeprefix(FILE_REVIEW).removeprefix(INTERACTIONS.rstrip()).strip():
            parser.error(f"Add actual observations to {inventory} before final review.")
        signed = snapshot(repo, head)
    if not signed or items["J01"]["status"] != "pass":
        signed = None
        for key in ("J01", "J02"):
            if items[key]["status"] == "pass":
                items[key].update(status="open", note="Repeat the final review after changes.")
    counts = Counter(item["status"] for item in items.values())
    remaining = [k for k, row in items.items() if row["status"] in ("open", "blocked")]
    ready = result["ok"] and not remaining and bool(signed) and (scope == "local" or online)
    now = datetime.now(timezone.utc)
    report = dict(repo=repo.name, scope=scope, head=head, snapshot=signed, inventory_hash=inventory_hash,
                  updated=now.isoformat(timespec="seconds"),
                  audit=result, online=online, ready=ready, counts={k: counts[k] for k in STATES},
                  remaining=remaining, items=items, public_files=files)
    if not args.preview:
        folder.mkdir(exist_ok=True)
        if args.new and state.exists():
            archive = folder / now.strftime("%Y%m%dT%H%M%S%fZ")
            archive.mkdir()
            for name in ("state.json", "review.md", "inventory.md", "public-files.md"):
                if (folder / name).exists():
                    (archive / name).write_bytes((folder / name).read_bytes())
            write_atomic(inventory, INVENTORY)
        elif not inventory.exists():
            write_atomic(inventory, INVENTORY)
        write_atomic(state, json.dumps(report, ensure_ascii=False, indent=2) + "\n")
        write_atomic(folder / "public-files.md", public_markdown(files))
        write_atomic(folder / "review.md", markdown(report))
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print(f'[i] {repo.name} · {scope} · {head[:10] or "uncommitted"} · {len(items)} checks')
        print(f'[i] {counts["pass"]} passed, {counts["na"]} inapplicable, {counts["blocked"]} blocked, {counts["open"]} open')
        print(f'[i] {len(files["tracked"])} indexed, {len(files["staged_removals"])} staged removals, '
              f'{len(files["untracked"])} untracked candidates, {len(files["flags"])} paths flagged, '
              f'{len(files["duplicate_groups"])} identical file groups')
        print(f'[i] Verifier passed {len(result["passed"])} checks' + (" including GitHub queries" if result["github_checked"] else ""))
        for issue in result["errors"]:
            print("[x]", issue)
        for warning in result["warnings"]:
            print("[!]", warning)
        if invalidated:
            print("[!] Review changed items and repeat final checks:", ", ".join(invalidated))
        for key in remaining:
            if items[key]["status"] == "blocked":
                print(f'[!] {key} {items[key]["note"]}')
        next_id = next((k for k in remaining if items[k]["status"] == "open"), None)
        if next_id:
            print(f'[i] Next · {next_id} {items[next_id]["task"]}')
        if not args.preview:
            print("[i] Public file review", folder / "public-files.md")
            print("[i] Inventory", inventory)
            print("[i] Review", folder / "review.md")
        print("[ok] Requested scope reviewed" if ready else "[!] Review incomplete" if remaining else "[!] Run --check to verify the result")
    return int(not result["ok"] or (args.check and not ready))


def main():
    if not sys.stdout.isatty():
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", required=True, type=Path, help="Root of the target Git checkout")
    parser.add_argument("--scope", choices=SCOPES, help="Start local or extend the current review")
    parser.add_argument("--new", action="store_true", help="Archive existing progress and start a fresh review")
    parser.add_argument("--record", nargs=3, action="append", default=[], metavar=("ID", "STATUS", "EVIDENCE"),
                        help="Record pass, na, blocked or open with a reason. Repeat for multiple items.")
    parser.add_argument("--preview", action="store_true", help="Read only, without creating a record")
    parser.add_argument("--github", action="store_true", help="Check GitHub identity, destination and metadata")
    parser.add_argument("--check", action="store_true", help="Require complete evidence and run online checks for publish or release")
    parser.add_argument("--json", action="store_true", help="Print the full review in JSON")
    args = parser.parse_args()
    try:
        return review(args, parser)
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        print(f"[x] {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
