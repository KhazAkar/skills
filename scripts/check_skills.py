#!/usr/bin/env python3
"""Consistency gates for the skills repo (the AGENTS.md contract).

Per skill under .agents/skills/ (excluding shared):
- SKILL.md frontmatter follows the Agent Skills spec (agentskills.io):
  top-level fields limited to name, description, license, compatibility,
  metadata, allowed-tools; name matches ^[a-z0-9]+(-[a-z0-9]+)*$ (max 64)
  and the folder name; description nonempty and <= 1024 chars; extra
  data (version, author, tags, constitution) lives in the metadata: map
- metadata.json: name matches the folder, version == latestVersion (integers),
  createdAt/updatedAt are valid ISO 8601 UTC timestamps, updatedAt does not
  go backwards vs the baseline ref - unless it equals the skill registry's
  own updated_at (the registry is the source of truth; its clock may lag).
  metadata version may not be ahead of the registry's version; the
  registry may be ahead of the ledger between a push and its ledger sync
- README.md: ## Skill ID matches metadata id, ## Version matches metadata version

Plus: every relative Markdown link in the repo resolves to an existing file.

Exits non-zero and prints every violation if any check fails.
"""
import json
import os
import re
import subprocess
import sys
import urllib.request
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS = ROOT / ".agents" / "skills"
MAX_DESCRIPTION = 1024
SEMVER = re.compile(r"^\d+\.\d+\.\d+$")
ISO8601 = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(\.\d+)?Z$")
FRONTMATTER = re.compile(r"\A---\n(.*?)\n---\n", re.S)
LINK = re.compile(r"\]\(([^)#\s]+)(?:#[^)]*)?\)")
REQUIRED_FIELDS = ["name", "description", "license"]
AGENT_SKILLS_FIELDS = {"name", "description", "license", "compatibility", "metadata", "allowed-tools"}
NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
TARGET_REF = os.environ.get("TARGET_REF", "origin/main")
# Illustrative example links that point at files a project would create,
# not at files in this repo (kept as examples, not real links).
EXAMPLE_LINKS = {"../decisions/adr-001.md", "subsystem-name/",
                "adr/<name>.md", "plan/<name>.md"}

errors = []


def err(msg):
    errors.append(msg)


def parse_ts(ts):
    """Parse an ISO 8601 UTC timestamp; return None if invalid or impossible."""
    if not isinstance(ts, str) or not ISO8601.match(ts):
        return None
    try:
        return datetime.fromisoformat(ts.replace("Z", "+00:00"))
    except ValueError:
        return None


REGISTRY_URL = "https://api.mistral.ai/mcp"
MAX_SKILL_DIRS = 500
_registry_skills = None
_registry_status = "not requested"


def registry_fields(name):
    """The skill registry's {updated_at, version} for name, or {}.

    Fetched lazily, once, over the MCP endpoint; needs MISTRAL_MCP_API_KEY
    in the environment. Any failure returns {} and the caller keeps
    the plain baseline rule - the gate stays usable offline.
    """
    global _registry_skills
    if _registry_skills is None:
        _registry_skills = fetch_registry_skills()
    return _registry_skills.get(name, {})


def registry_updated_at(name):
    """The skill registry's updated_at for name, or None."""
    return registry_fields(name).get("updated_at")


def registry_version(name):
    """The skill registry's version for name, or None."""
    return registry_fields(name).get("version")


def eligible_repo_skills():
    """Folders the validation loop actually checks: a skill dir with
    SKILL.md (parseable frontmatter), metadata.json and README.md.
    Returns None if SKILLS exceeds MAX_SKILL_DIRS so coverage degrades
    gracefully without aborting CI."""
    eligible = set()
    for idx, p in enumerate(SKILLS.iterdir(), 1):
        if idx > MAX_SKILL_DIRS:
            return None
        if not p.is_dir() or p.name == "shared":
            continue
        if not ((p / "SKILL.md").is_file()
                and (p / "metadata.json").is_file()
                and (p / "README.md").is_file()):
            continue
        if frontmatter_fields((p / "SKILL.md").read_text(encoding="utf-8")) is None:
            continue
        eligible.add(p.name)
    return eligible


def _parse_registry_rows(rows):
    """Build {name: fields} and status string from a list_skills rows list."""
    repo_names = eligible_repo_skills()
    if not rows:
        if repo_names is None:
            return {}, (f"empty: 0 checked skills matched in registry "
                        f"(empty catalogue; coverage unavailable: skills "
                        f"directory exceeds {MAX_SKILL_DIRS} entries); "
                        f"verify registry account and scope")
        return {}, (f"empty: 0/{len(repo_names)} checked skills matched "
                    f"in registry (empty catalogue); "
                    f"verify registry account and scope")
    skills = {}
    usable_rows = 0
    for s in rows:
        if isinstance(s, dict) and "name" in s:
            usable_rows += 1
            skills[s["name"]] = {"updated_at": s.get("updated_at"),
                                 "version": s.get("version")}
    if usable_rows == 0:
        return {}, (f"unavailable: {len(rows)} catalogue rows "
                    f"fetched, none carried a usable name")
    if repo_names is None:
        return skills, (f"active: {usable_rows} of {len(rows)} rows usable "
                        f"(coverage unavailable: skills directory exceeds "
                        f"{MAX_SKILL_DIRS} entries)")
    matched = len(repo_names & set(skills))
    base = (f"active: {matched}/{len(repo_names)} checked skills matched "
            f"in registry ({usable_rows} of {len(rows)} rows usable)")
    if matched == 0:
        return skills, f"{base}; verify registry account and scope"
    return skills, base


def fetch_registry_skills():
    """One list_skills call; returns {name: updated_at} or {}.

    The registry comparison is best-effort so the gate remains usable
    offline, but its state is explicit in the final output. A missing
    key or unavailable registry must never look like a successful
    registry validation.
    """
    global _registry_status
    key = os.environ.get("MISTRAL_MCP_API_KEY")
    if not key:
        _registry_status = "skipped: MISTRAL_MCP_API_KEY is not set"
        return {}
    rpc = {"jsonrpc": "2.0", "id": 1, "method": "tools/call",
           "params": {"name": "list_skills", "arguments": {"limit": 200}}}
    req = urllib.request.Request(
        REGISTRY_URL, data=json.dumps(rpc).encode(),
        headers={"Authorization": f"Bearer {key}",
                 "Content-Type": "application/json",
                 "Accept": "application/json, text/event-stream"})
    try:
        with urllib.request.urlopen(req, timeout=5) as resp:
            raw = resp.read().decode()
    except OSError as exc:
        _registry_status = f"unavailable: {exc}"
        return {}
    for line in raw.splitlines():
        line = line.removeprefix("data:").strip()
        try:
            msg = json.loads(line)
        except json.JSONDecodeError:
            continue
        result = msg.get("result", {})
        if result.get("isError"):
            _registry_status = "unavailable: list_skills returned a tool error"
            return {}
        for block in result.get("content", []):
            if block.get("type") != "text":
                continue
            try:
                data = json.loads(block["text"])
            except (json.JSONDecodeError, KeyError):
                continue
            if not isinstance(data.get("skills"), list):
                _registry_status = "unavailable: unrecognised list_skills response"
                return {}
            skills, _registry_status = _parse_registry_rows(data["skills"])
            return skills
    _registry_status = "unavailable: unrecognised list_skills response"
    return {}


def frontmatter_fields(text):
    """Parse SKILL.md frontmatter into a flat {key: value} dict.

    Top-level keys keep their hyphens so the Agent Skills allowlist sees
    them; metadata: entries land as "metadata.<key>". Anything that is
    not a scalar key: value line (list items, nested maps, inline
    metadata: {..}) is collected under "__anomalies__" instead of being
    silently dropped, so invalid frontmatter cannot pass as valid."""
    m = FRONTMATTER.match(text)
    if not m:
        return None
    fields = {}
    anomalies = []
    in_metadata = False
    for line in m.group(1).splitlines():
        if not line.strip():
            continue
        if re.match(r"^metadata:\s*$", line):
            in_metadata = True
            continue
        fm = re.match(r'^([A-Za-z][\w-]*):\s*(.*)


def fmget(fields, key):
    """Top-level field, or the same key inside the metadata: map."""
    return fields.get(key, fields.get("metadata." + key, ""))

for skill_dir in sorted(p for p in SKILLS.iterdir() if p.is_dir() and p.name != "shared"):
    name = skill_dir.name
    skill_md = skill_dir / "SKILL.md"
    meta_path = skill_dir / "metadata.json"
    readme = skill_dir / "README.md"
    if not (skill_md.is_file() and meta_path.is_file() and readme.is_file()):
        err(f"{name}: missing SKILL.md, metadata.json or README.md")
        continue

    fields = frontmatter_fields(skill_md.read_text(encoding="utf-8"))
    if fields is None:
        err(f"{name}: SKILL.md has no YAML frontmatter")
        continue
    for anomaly in fields.pop("__anomalies__", []):
        err(f"{name}: frontmatter {anomaly}")
    for field in REQUIRED_FIELDS:
        if field not in fields:
            err(f"{name}: SKILL.md frontmatter is missing required field {field!r}")
    top = {k for k in fields if "." not in k}
    unknown = top - AGENT_SKILLS_FIELDS
    if unknown:
        err(f"{name}: frontmatter fields outside the Agent Skills spec: {sorted(unknown)} (move them into metadata:)")
    nm = fields.get("name", "")
    if not (1 <= len(nm) <= 64 and NAME_RE.match(nm)):
        err(f"{name}: name {nm!r} violates ^[a-z0-9]+(-[a-z0-9]+)*$ (1-64 chars)")
    if not fmget(fields, "author"):
        err(f"{name}: metadata author is empty")
    if fields.get("name") != name:
        err(f"{name}: frontmatter name is {fields.get('name')!r}")
    desc = fields.get("description", "")
    if not desc:
        err(f"{name}: description is empty")
    if len(desc) > MAX_DESCRIPTION:
        err(f"{name}: description is {len(desc)} chars (max {MAX_DESCRIPTION})")
    version = fmget(fields, "version")
    if not SEMVER.match(version):
        err(f"{name}: SKILL.md version {version!r} is not MAJOR.MINOR.PATCH")

    meta = json.loads(meta_path.read_text(encoding="utf-8"))
    if meta.get("name") != name:
        err(f"{name}: metadata name is {meta.get('name')!r}")
    v, lv = meta.get("version"), meta.get("latestVersion")
    if not (isinstance(v, int) and isinstance(lv, int) and v == lv):
        err(f"{name}: metadata version/latestVersion must be equal integers, got {v!r}/{lv!r}")
    reg_v = registry_version(name)
    if reg_v is not None and isinstance(v, int) and v > reg_v:
        err(f"{name}: metadata version {v} is ahead of the registry's {reg_v} - a ledger bump without a landed push")
    for ts_field in ("createdAt", "updatedAt"):
        ts = meta.get(ts_field, "")
        if parse_ts(ts) is None:
            err(f"{name}: metadata {ts_field} is not a valid ISO 8601 UTC timestamp: {ts!r}")
    baseline = subprocess.run(
        ["git", "rev-parse", "--verify", "--quiet", TARGET_REF],
        capture_output=True, text=True,
    )
    if baseline.returncode != 0:
        err(f"{name}: cannot read baseline ref {TARGET_REF}; fetch it before running the gate")
    else:
        old = subprocess.run(
            ["git", "show", f"{TARGET_REF}:{meta_path.relative_to(ROOT)}"],
            capture_output=True, text=True,
        )
        if old.returncode == 0:
            try:
                old_ts = parse_ts(json.loads(old.stdout).get("updatedAt", ""))
            except json.JSONDecodeError:
                old_ts = None
            new_ts = parse_ts(meta.get("updatedAt", ""))
            if old_ts is not None and new_ts is not None and new_ts < old_ts:
                reg_ts = parse_ts(registry_updated_at(name) or "")
                if reg_ts != new_ts:
                    err(f"{name}: updatedAt went backwards vs {TARGET_REF} ({old.stdout and json.loads(old.stdout).get('updatedAt')} -> {meta.get('updatedAt')})")
        # returncode != 0 with a valid baseline ref means the skill is new on
        # this branch: no baseline metadata exists, which is legitimate.

    readme_text = readme.read_text(encoding="utf-8")
    rid = re.search(r"## Skill ID\s*\n\s*(\S+)", readme_text)
    rver = re.search(r"## Version\s*\n\s*(\d+)", readme_text)
    if not rid or rid.group(1) != meta.get("id"):
        err(f"{name}: README Skill ID does not match metadata id")
    if not rver or rver.group(1) != str(v):
        err(f"{name}: README Version {rver.group(1) if rver else None!r} != metadata version {v!r}")

for md in sorted(ROOT.rglob("*.md")):
    if ".git" in md.parts:
        continue
    for link in LINK.findall(md.read_text(encoding="utf-8")):
        if link.startswith(("http://", "https://", "mailto:")) or link in EXAMPLE_LINKS:
            continue
        target = (md.parent / link).resolve()
        if not target.exists():
            err(f"{md.relative_to(ROOT)}: broken link -> {link}")

print(f"registry validation: {_registry_status}")
if errors:
    print("SKILL CHECK FAILED:")
    for e in errors:
        print(f"  - {e}")
    sys.exit(1)
print("skill checks passed")
, line)
        if fm:
            in_metadata = False
            key, val = fm.group(1), fm.group(2).strip()
            if len(val) >= 2 and val[0] == '"' and val[-1] == '"':
                val = val[1:-1]
            if key == "metadata" and val:
                anomalies.append("metadata must be a block map of string keys to string values, got inline value " + repr(val))
            fields[key] = val
            continue
        if in_metadata:
            mm = re.match(r'^\s+([A-Za-z][\w-]*):\s*"?(.*?)"?\s*


def fmget(fields, key):
    """Top-level field, or the same key inside the metadata: map."""
    return fields.get(key, fields.get("metadata." + key, ""))

for skill_dir in sorted(p for p in SKILLS.iterdir() if p.is_dir() and p.name != "shared"):
    name = skill_dir.name
    skill_md = skill_dir / "SKILL.md"
    meta_path = skill_dir / "metadata.json"
    readme = skill_dir / "README.md"
    if not (skill_md.is_file() and meta_path.is_file() and readme.is_file()):
        err(f"{name}: missing SKILL.md, metadata.json or README.md")
        continue

    fields = frontmatter_fields(skill_md.read_text(encoding="utf-8"))
    if fields is None:
        err(f"{name}: SKILL.md has no YAML frontmatter")
        continue
    for field in REQUIRED_FIELDS:
        if field not in fields:
            err(f"{name}: SKILL.md frontmatter is missing required field {field!r}")
    top = {k for k in fields if "." not in k}
    unknown = top - AGENT_SKILLS_FIELDS
    if unknown:
        err(f"{name}: frontmatter fields outside the Agent Skills spec: {sorted(unknown)} (move them into metadata:)")
    nm = fields.get("name", "")
    if not (1 <= len(nm) <= 64 and NAME_RE.match(nm)):
        err(f"{name}: name {nm!r} violates ^[a-z0-9]+(-[a-z0-9]+)*$ (1-64 chars)")
    if not fmget(fields, "author"):
        err(f"{name}: metadata author is empty")
    if fields.get("name") != name:
        err(f"{name}: frontmatter name is {fields.get('name')!r}")
    desc = fields.get("description", "")
    if not desc:
        err(f"{name}: description is empty")
    if len(desc) > MAX_DESCRIPTION:
        err(f"{name}: description is {len(desc)} chars (max {MAX_DESCRIPTION})")
    version = fmget(fields, "version")
    if not SEMVER.match(version):
        err(f"{name}: SKILL.md version {version!r} is not MAJOR.MINOR.PATCH")

    meta = json.loads(meta_path.read_text(encoding="utf-8"))
    if meta.get("name") != name:
        err(f"{name}: metadata name is {meta.get('name')!r}")
    v, lv = meta.get("version"), meta.get("latestVersion")
    if not (isinstance(v, int) and isinstance(lv, int) and v == lv):
        err(f"{name}: metadata version/latestVersion must be equal integers, got {v!r}/{lv!r}")
    reg_v = registry_version(name)
    if reg_v is not None and isinstance(v, int) and v > reg_v:
        err(f"{name}: metadata version {v} is ahead of the registry's {reg_v} - a ledger bump without a landed push")
    for ts_field in ("createdAt", "updatedAt"):
        ts = meta.get(ts_field, "")
        if parse_ts(ts) is None:
            err(f"{name}: metadata {ts_field} is not a valid ISO 8601 UTC timestamp: {ts!r}")
    baseline = subprocess.run(
        ["git", "rev-parse", "--verify", "--quiet", TARGET_REF],
        capture_output=True, text=True,
    )
    if baseline.returncode != 0:
        err(f"{name}: cannot read baseline ref {TARGET_REF}; fetch it before running the gate")
    else:
        old = subprocess.run(
            ["git", "show", f"{TARGET_REF}:{meta_path.relative_to(ROOT)}"],
            capture_output=True, text=True,
        )
        if old.returncode == 0:
            try:
                old_ts = parse_ts(json.loads(old.stdout).get("updatedAt", ""))
            except json.JSONDecodeError:
                old_ts = None
            new_ts = parse_ts(meta.get("updatedAt", ""))
            if old_ts is not None and new_ts is not None and new_ts < old_ts:
                reg_ts = parse_ts(registry_updated_at(name) or "")
                if reg_ts != new_ts:
                    err(f"{name}: updatedAt went backwards vs {TARGET_REF} ({old.stdout and json.loads(old.stdout).get('updatedAt')} -> {meta.get('updatedAt')})")
        # returncode != 0 with a valid baseline ref means the skill is new on
        # this branch: no baseline metadata exists, which is legitimate.

    readme_text = readme.read_text(encoding="utf-8")
    rid = re.search(r"## Skill ID\s*\n\s*(\S+)", readme_text)
    rver = re.search(r"## Version\s*\n\s*(\d+)", readme_text)
    if not rid or rid.group(1) != meta.get("id"):
        err(f"{name}: README Skill ID does not match metadata id")
    if not rver or rver.group(1) != str(v):
        err(f"{name}: README Version {rver.group(1) if rver else None!r} != metadata version {v!r}")

for md in sorted(ROOT.rglob("*.md")):
    if ".git" in md.parts:
        continue
    for link in LINK.findall(md.read_text(encoding="utf-8")):
        if link.startswith(("http://", "https://", "mailto:")) or link in EXAMPLE_LINKS:
            continue
        target = (md.parent / link).resolve()
        if not target.exists():
            err(f"{md.relative_to(ROOT)}: broken link -> {link}")

print(f"registry validation: {_registry_status}")
if errors:
    print("SKILL CHECK FAILED:")
    for e in errors:
        print(f"  - {e}")
    sys.exit(1)
print("skill checks passed")
, line)
            if mm:
                fields["metadata." + mm.group(1)] = mm.group(2)
            else:
                anomalies.append("metadata entry " + repr(line.strip()) + " is not a string-to-string mapping")
            continue
        anomalies.append("unparseable frontmatter line " + repr(line.strip()))
    fields["__anomalies__"] = anomalies
    return fields


def fmget(fields, key):
    """Top-level field, or the same key inside the metadata: map."""
    return fields.get(key, fields.get("metadata." + key, ""))

for skill_dir in sorted(p for p in SKILLS.iterdir() if p.is_dir() and p.name != "shared"):
    name = skill_dir.name
    skill_md = skill_dir / "SKILL.md"
    meta_path = skill_dir / "metadata.json"
    readme = skill_dir / "README.md"
    if not (skill_md.is_file() and meta_path.is_file() and readme.is_file()):
        err(f"{name}: missing SKILL.md, metadata.json or README.md")
        continue

    fields = frontmatter_fields(skill_md.read_text(encoding="utf-8"))
    if fields is None:
        err(f"{name}: SKILL.md has no YAML frontmatter")
        continue
    for field in REQUIRED_FIELDS:
        if field not in fields:
            err(f"{name}: SKILL.md frontmatter is missing required field {field!r}")
    top = {k for k in fields if "." not in k}
    unknown = top - AGENT_SKILLS_FIELDS
    if unknown:
        err(f"{name}: frontmatter fields outside the Agent Skills spec: {sorted(unknown)} (move them into metadata:)")
    nm = fields.get("name", "")
    if not (1 <= len(nm) <= 64 and NAME_RE.match(nm)):
        err(f"{name}: name {nm!r} violates ^[a-z0-9]+(-[a-z0-9]+)*$ (1-64 chars)")
    if not fmget(fields, "author"):
        err(f"{name}: metadata author is empty")
    if fields.get("name") != name:
        err(f"{name}: frontmatter name is {fields.get('name')!r}")
    desc = fields.get("description", "")
    if not desc:
        err(f"{name}: description is empty")
    if len(desc) > MAX_DESCRIPTION:
        err(f"{name}: description is {len(desc)} chars (max {MAX_DESCRIPTION})")
    version = fmget(fields, "version")
    if not SEMVER.match(version):
        err(f"{name}: SKILL.md version {version!r} is not MAJOR.MINOR.PATCH")

    meta = json.loads(meta_path.read_text(encoding="utf-8"))
    if meta.get("name") != name:
        err(f"{name}: metadata name is {meta.get('name')!r}")
    v, lv = meta.get("version"), meta.get("latestVersion")
    if not (isinstance(v, int) and isinstance(lv, int) and v == lv):
        err(f"{name}: metadata version/latestVersion must be equal integers, got {v!r}/{lv!r}")
    reg_v = registry_version(name)
    if reg_v is not None and isinstance(v, int) and v > reg_v:
        err(f"{name}: metadata version {v} is ahead of the registry's {reg_v} - a ledger bump without a landed push")
    for ts_field in ("createdAt", "updatedAt"):
        ts = meta.get(ts_field, "")
        if parse_ts(ts) is None:
            err(f"{name}: metadata {ts_field} is not a valid ISO 8601 UTC timestamp: {ts!r}")
    baseline = subprocess.run(
        ["git", "rev-parse", "--verify", "--quiet", TARGET_REF],
        capture_output=True, text=True,
    )
    if baseline.returncode != 0:
        err(f"{name}: cannot read baseline ref {TARGET_REF}; fetch it before running the gate")
    else:
        old = subprocess.run(
            ["git", "show", f"{TARGET_REF}:{meta_path.relative_to(ROOT)}"],
            capture_output=True, text=True,
        )
        if old.returncode == 0:
            try:
                old_ts = parse_ts(json.loads(old.stdout).get("updatedAt", ""))
            except json.JSONDecodeError:
                old_ts = None
            new_ts = parse_ts(meta.get("updatedAt", ""))
            if old_ts is not None and new_ts is not None and new_ts < old_ts:
                reg_ts = parse_ts(registry_updated_at(name) or "")
                if reg_ts != new_ts:
                    err(f"{name}: updatedAt went backwards vs {TARGET_REF} ({old.stdout and json.loads(old.stdout).get('updatedAt')} -> {meta.get('updatedAt')})")
        # returncode != 0 with a valid baseline ref means the skill is new on
        # this branch: no baseline metadata exists, which is legitimate.

    readme_text = readme.read_text(encoding="utf-8")
    rid = re.search(r"## Skill ID\s*\n\s*(\S+)", readme_text)
    rver = re.search(r"## Version\s*\n\s*(\d+)", readme_text)
    if not rid or rid.group(1) != meta.get("id"):
        err(f"{name}: README Skill ID does not match metadata id")
    if not rver or rver.group(1) != str(v):
        err(f"{name}: README Version {rver.group(1) if rver else None!r} != metadata version {v!r}")

for md in sorted(ROOT.rglob("*.md")):
    if ".git" in md.parts:
        continue
    for link in LINK.findall(md.read_text(encoding="utf-8")):
        if link.startswith(("http://", "https://", "mailto:")) or link in EXAMPLE_LINKS:
            continue
        target = (md.parent / link).resolve()
        if not target.exists():
            err(f"{md.relative_to(ROOT)}: broken link -> {link}")

print(f"registry validation: {_registry_status}")
if errors:
    print("SKILL CHECK FAILED:")
    for e in errors:
        print(f"  - {e}")
    sys.exit(1)
print("skill checks passed")
