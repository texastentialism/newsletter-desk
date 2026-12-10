# newsletter-desk

> An editorial desk for your newsletter, with its sources attached.

Six Claude Code subagents for people who write, build, or automate a newsletter. One plans the issue, and the others edit the voice, check the sourcing, build the HTML, review it on a phone, and write the subject line. When an agent credits a rule to Axios, The Hustle, Apple, or Nielsen Norman Group, the agent file links the source, and the agent is told to say "my judgment" when it has none.

## The Agents

| Agent | Use it to |
|---|---|
| `newsletter-advisor` | Decide the whole-issue question first: structure, what leads, what to cut. Routes detail work to the others. |
| `editorial-voice-specialist` | Line-edit prose that reads like a model wrote it. Audits, rewrites, or drafts against a reader brief. |
| `newsletter-sourcing-advisor` | Find thin, single-source, or hedged items, rewrite them for depth, and triage which stories earn space. |
| `email-rendering-engineer` | Audit or write HTML email: dark mode, Outlook for Windows, Gmail style limits and clipping. |
| `mobile-email-ux-specialist` | Check how an email reads on a phone: the first screen, tap targets, headings, link text, accessibility. |
| `copywriter` | Write subject lines, preview text, headlines, and calls to action in your project's voice. It reads your voice guide or asks for one, and never changes a fact. |

The [`examples/`](examples/) folder has a deliberately flawed sample issue, a flawed sample email, and the unedited output of each agent run against them.

## Install

As a plugin, from inside Claude Code:

```
/plugin marketplace add texastentialism/newsletter-desk
/plugin install newsletter-desk@newsletter-desk
```

Or from your shell:

```sh
claude plugin marketplace add texastentialism/newsletter-desk
claude plugin install newsletter-desk@newsletter-desk
```

Plugin agents are named with the plugin prefix, such as `newsletter-desk:copywriter`.

To use a single agent without the plugin, copy its file into your agents folder:

```sh
git clone https://github.com/texastentialism/newsletter-desk.git
mkdir -p ~/.claude/agents
cp newsletter-desk/agents/editorial-voice-specialist.md ~/.claude/agents/
```

If you copy single files, two things change. Handoffs name the other agents in this set, so if you didn't copy those, Claude handles that part itself. And if you already have an agent with the same name (`copywriter` is common), `cp` overwrites a file with the same name, and two agents with the same `name` field conflict, so rename the file and its `name` field first.

## Usage

Ask Claude Code for the job, and it picks the agent from its description:

- "Audit this week's issue for AI-sounding prose." (voice)
- "Which of these eight stories should make tomorrow's digest?" (sourcing)
- "Why does this email break in Outlook dark mode?" (rendering)
- "Review newsletter.html for phone readers." (mobile)

To call one directly, mention it: `@agent-newsletter-desk:newsletter-advisor review drafts/issue-42.md`.

The agents don't set a model, so they use your session's model. Every agent can use web search and fetch, so it can check current facts such as Gmail's CSS support. The copywriter can't write files. The rendering and mobile agents can run shell commands if you approve them, for example to render a page in a headless browser.

## How The Sources Were Checked

Each agent ends with a Sources section, with the date the sources were checked. In December 2026, all 92 claims the agents attribute to a named person, company, publication, or standard were compared with the page they cite. [docs/claims.md](docs/claims.md) lists each claim, its source, and its status, plus the claims that were cut. Claims that page didn't support were cut, corrected, or relabeled as the agent's own judgment. Rules with no source are listed under each agent's house rules. The offline tests keep a list of the cut claims so they can't come back unnoticed.

Email client behavior changes. Where a source is dated, the agent says so, and the rendering agent defers to [Can I email](https://www.caniemail.com) for current support.

## Tests

```sh
python3 -m unittest discover -s tests -v
claude plugin validate .
```

The tests use only the Python standard library and make no network calls. They check frontmatter fields, that every URL an agent uses is listed in its Sources, that every handoff names an agent this plugin ships, the manifests, the list of cut claims, and that rules once misattributed don't reappear under a named source.

## How It Was Built

Built with Claude Code.

## License

MIT. See [LICENSE](LICENSE).
