"""Offline checks for the agent files and plugin manifests.

Run from the repo root:  python3 -m unittest discover -s tests -v
Standard library only. No network.
"""

import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
AGENTS = sorted((ROOT / "agents").glob("*.md"))

# Frontmatter fields Claude Code reads for plugin agents (code.claude.com/docs, plugins/components).
SUPPORTED_FIELDS = {
    "name", "description", "model", "effort", "maxTurns", "autoCompactWindow",
    "tools", "disallowedTools", "skills", "memory", "background", "omitClaudeMd",
    "isolation", "color",
}

# Claims that circulated in earlier drafts of these agents and failed a check
# against the source they were credited to. Each entry: text, reason.
UNVERIFIED_CLAIMS = [
    ("99.9%", "Robbins's sample: 2 of 6,000 passed; no 99.9% figure in the source"),
    ("57%", "not in the NN/g newsletter article (it reports 35% skimmed a small part)"),
    ("41.6%", "no source found for this mobile share"),
    ("+15%", "no source found for a responsive-design click lift"),
    ("NVO", "not in Smart Brevity; invented acronym"),
    ("insiderly", "not in the cited Puck source"),
    ("skip a week", "not said by Rachitsky in the cited interview"),
    ("28-part", "the cited '28' was one guest post, not a series"),
    ("Saturday", "Particle sports-feed anecdote is not in the cited source"),
    ("59px", "44 pt is about 44 CSS px on iOS, not 59"),
    ("8pt minimum", "Apple HIG recommends about 12 pt or 24 pt of padding, not 8"),
    ("10M+", "no source for a 10M+ daily readership claim"),
    ("impossibly consistent", "the article author's line, not Lieberman's"),
]

# Rules that are fine as house rules but are not in the source they were once credited to.
# These must not appear inside a section that attributes rules to named sources.
NOT_FROM_SOURCE = [
    ("delete the first sentence", "not in Sam Parr's article"),
    ("stronger verb", "Parr says -ly adverbs weaken writing; the replacement advice is not his"),
    ("one CSS pixel", "not on the Apple HIG page"),
]

ATTRIBUTED_HEADINGS = ("## Published", "## What you can cite", "## What the sources establish")

# Kebab-case names that look like agent handoffs (role-like suffix), plus bare "copywriter".
HANDOFF = re.compile(r"\b(?:[a-z]+-)+(?:advisor|specialist|engineer|editor|reviewer|writer|designer|"
                     r"researcher|tester|checker|strategist|architect|operator)\b|\bcopywriter\b")

PRIVATE_PATTERNS = [
    (re.compile(r"/Users/|~/\.claude/(?!agents\b)|\$HOME"), "machine-specific path"),
    (re.compile(r"claude\.ai/code/session"), "session link"),
    (re.compile(r"@gmail\.com", re.I), "personal email"),
]

URL = re.compile(r"https?://[^\s)>\]`]+")


def split_frontmatter(text):
    if not text.startswith("---\n"):
        return None, text
    end = text.find("\n---\n", 4)
    if end == -1:
        return None, text
    fields = {}
    for line in text[4:end].splitlines():
        key, _, value = line.partition(":")
        fields[key.strip()] = value.strip()
    return fields, text[end + 5:]


class TestAgentFiles(unittest.TestCase):
    def test_six_agents_present(self):
        self.assertEqual(len(AGENTS), 6, [p.name for p in AGENTS])

    def test_frontmatter(self):
        for path in AGENTS:
            with self.subTest(agent=path.name):
                fields, _ = split_frontmatter(path.read_text())
                self.assertIsNotNone(fields, "missing or unclosed frontmatter")
                self.assertEqual(fields.get("name"), path.stem, "name must match file name")
                self.assertRegex(fields["name"], r"^[a-z0-9]+(-[a-z0-9]+)*$")
                self.assertGreater(len(fields.get("description", "")), 80)
                unknown = set(fields) - SUPPORTED_FIELDS
                self.assertFalse(unknown, f"unsupported frontmatter fields: {unknown}")

    def test_no_unverified_claims(self):
        for path in AGENTS:
            text = path.read_text()
            for claim, reason in UNVERIFIED_CLAIMS:
                with self.subTest(agent=path.name, claim=claim):
                    self.assertNotIn(claim, text, reason)

    def test_rules_not_credited_to_wrong_source(self):
        for path in AGENTS:
            _, body = split_frontmatter(path.read_text())
            for section in re.split(r"(?m)^(?=## )", body):
                if not section.startswith(ATTRIBUTED_HEADINGS):
                    continue
                for phrase, reason in NOT_FROM_SOURCE:
                    with self.subTest(agent=path.name, phrase=phrase):
                        self.assertNotIn(phrase, section, reason)

    def test_cited_agents_have_rule_and_sources(self):
        for path in AGENTS:
            text = path.read_text()
            _, body = split_frontmatter(text)
            if not URL.search(body):
                continue
            with self.subTest(agent=path.name):
                self.assertIn("## Citation rule", body)
                self.assertIn("## Sources", body)

    def test_every_url_is_listed_in_sources(self):
        for path in AGENTS:
            _, body = split_frontmatter(path.read_text())
            if "## Sources" not in body:
                continue
            before, sources = body.split("## Sources", 1)
            listed = set(URL.findall(sources))
            for url in URL.findall(before):
                with self.subTest(agent=path.name, url=url):
                    self.assertIn(url, listed, "URL used in body but missing from Sources")

    def test_handoffs_point_to_real_agents(self):
        names = {p.stem for p in AGENTS}
        for path in AGENTS:
            for name in set(HANDOFF.findall(URL.sub("", path.read_text()))):
                with self.subTest(agent=path.name, handoff=name):
                    self.assertIn(name, names, "handoff to an agent this plugin doesn't ship")

    def test_no_private_details(self):
        files = [p for p in ROOT.rglob("*") if p.is_file() and ".git" not in p.parts
                 and p.suffix in {".md", ".json", ".py", ".html"} and p != Path(__file__).resolve()]
        for path in files:
            text = path.read_text()
            for pattern, label in PRIVATE_PATTERNS:
                with self.subTest(file=str(path.relative_to(ROOT)), check=label):
                    self.assertIsNone(pattern.search(text), label)


class TestClaimsList(unittest.TestCase):
    def test_claims_cite_urls_the_agents_list(self):
        agent_sources = set()
        for path in AGENTS:
            _, body = split_frontmatter(path.read_text())
            if "## Sources" in body:
                agent_sources |= set(URL.findall(body.split("## Sources", 1)[1]))
        claims = (ROOT / "docs" / "claims.md").read_text()
        for url in set(URL.findall(claims)):
            with self.subTest(url=url):
                self.assertIn(url, agent_sources, "claims.md cites a URL no agent lists in Sources")

    def test_stated_total_matches_rows(self):
        claims = (ROOT / "docs" / "claims.md").read_text()
        rows = len(re.findall(r"(?m)^\| \d+ \|", claims))
        total = int(re.search(r"Total: (\d+) claims", claims).group(1))
        self.assertEqual(rows, total)
        readme = (ROOT / "README.md").read_text()
        self.assertIn(f"all {total} claims", readme)


class TestExampleCounts(unittest.TestCase):
    """Recompute every word and character count the example outputs state."""

    OUTPUTS = sorted((ROOT / "examples" / "outputs").glob("*.md"))
    SUBJECT_CHARS = re.compile(r"Subject: (.+?) \((\d+) (?:chars|characters)\)")
    QUOTED_WORDS = re.compile(r'"([^"]+)" \((\d+) words\)')
    STATED_WORDS = re.compile(r"is (\d+) words[^\n]*?Before: \"([^\"]+)\"")

    def test_counts_match(self):
        checked = 0
        for path in self.OUTPUTS:
            text = path.read_text()
            for subject, n in self.SUBJECT_CHARS.findall(text):
                with self.subTest(file=path.name, subject=subject):
                    self.assertEqual(len(subject), int(n))
                checked += 1
            for quote, n in self.QUOTED_WORDS.findall(text):
                with self.subTest(file=path.name, quote=quote):
                    self.assertEqual(len(quote.split()), int(n))
                checked += 1
            for n, quote in self.STATED_WORDS.findall(text):
                with self.subTest(file=path.name, quote=quote):
                    self.assertEqual(len(quote.split()), int(n))
                checked += 1
        self.assertGreater(checked, 0, "no counts found; the patterns may be stale")


class TestManifests(unittest.TestCase):
    def test_plugin_and_marketplace_agree(self):
        plugin = json.loads((ROOT / ".claude-plugin/plugin.json").read_text())
        market = json.loads((ROOT / ".claude-plugin/marketplace.json").read_text())
        self.assertEqual(len(market["plugins"]), 1)
        entry = market["plugins"][0]
        self.assertEqual(entry["name"], plugin["name"])
        self.assertEqual(entry["source"], "./")
        self.assertIn("name", market["owner"])
        self.assertEqual(plugin["license"], "MIT")


if __name__ == "__main__":
    unittest.main()
