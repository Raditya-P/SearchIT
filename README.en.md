<div align="center">

<img src="assets/icon.svg" alt="SearchIT logo" width="160" height="160">

# SearchIT

**Search what matters**

<p>
<a href="README.md"><img src="https://img.shields.io/badge/Bahasa_Indonesia-6b7280?style=for-the-badge" alt="Baca dalam Bahasa Indonesia"></a>
<a href="README.en.md"><img src="https://img.shields.io/badge/English-ce1126?style=for-the-badge" alt="English (this page)"></a>
</p>

<p>
<a href="#license-and-credits"><img src="https://img.shields.io/badge/license-MIT_%2B_CC_BY_4.0-blue" alt="MIT and CC BY 4.0 licenses"></a>
<img src="https://img.shields.io/badge/Claude_Code-plugin-D97757" alt="Claude Code plugin">
<img src="https://img.shields.io/badge/Agent_Skills-10-333333" alt="10 skills">
<img src="https://img.shields.io/badge/Python-3.12+-3776AB?logo=python&logoColor=white" alt="Python 3.12 or newer">
</p>

[Features](#features) · [How It Works](#how-it-works) · [Quick Start](#quick-start) · [Usage Examples](#usage-examples) · [Documentation](#documentation)

</div>

SearchIT is an open-source plugin for Claude Code with 10 skills for research and recon. You write a topic or a company name in plain language, and an AI agent looks for what was said about it over roughly the last 30 days on Reddit, X, YouTube, TikTok, Hacker News, GitHub, Polymarket and other sources, then sums it up with links. For a domain you own or have permission to test, the recon skills help you map the assets that are visible from the internet and assess their risk.

> [!WARNING]
> **Recon is for authorized targets only.** Use the recon skills only on domains and systems you own, or whose owner has given you written permission. Testing a system without permission is against the law. Read the [limits on use](docs/recon/README.md#authorization) before you start.

<div align="center">
<img src="assets/banner.png" alt="SearchIT: topic research, a company's public footprint and authorized recon" width="90%">
</div>

## Features

| | Feature | What you get |
|---|---|---|
| 🔎 | **Topic research** | [`searchit-research`](skills/searchit-research/SKILL.md) searches many sources at once, merges discussions of the same story, and writes a summary with links to the originals. |
| 📊 | **Ranked results** | The score of each result comes mainly from its relevance to the topic, plus engagement and freshness. Upvotes, likes, views or comments are shown with it. |
| 🆚 | **Comparisons and trends** | Write `A vs B` to get a comparison table, or ask what is trending in a field to get a list of topics. |
| 🏢 | **Company research** | Besides public discussion, the research skill reads the company's careers pages and its recent US patent filings, without an API key. |
| 👣 | **Passive Footprint** | When you check a vendor or ask about a company's security, research can add [this section](skills/searchit-research/references/company-footprint.md): whether its email domain can be spoofed (from MX, SPF and DMARC) and which hostnames appear in certificate transparency logs. The data comes only from public DNS resolvers and crt.sh, not from the company's systems. |
| 🧭 | **Recon method and material** | [`osint-methodology`](skills/osint-methodology/README.md) covers stages, priorities and how to rate findings. [`offensive-osint`](skills/offensive-osint/README.md) holds wordlists, dorks, regex patterns for secrets and sample commands. |
| 🗺️ | **Organization attack surface** | [`org-attack-surface`](skills/org-attack-surface/README.md) goes from the legal entity to its subsidiaries, domains and IP blocks, with a confidence level for who owns each one. |
| ✉️ | **Email domain security** | [`email-domain-security`](skills/email-domain-security/README.md) works out whether a domain can be spoofed as an email sender and checks the risk in its SPF `include` chain, from DNS records alone. |
| ☁️ | **Cloud and SaaS** | [`cloud-saas-exposure`](skills/cloud-saas-exposure/README.md) looks for open S3, GCS and Azure buckets, dependency confusion risk on npm and PyPI, and exposed Kubernetes and CI services. |
| 🪪 | **Identity providers** | [`identity-provider-recon`](skills/identity-provider-recon/README.md) identifies Microsoft Entra, Okta, ADFS and Google Workspace tenants and federation. It can check whether an account exists, and that check shows up in the target's logs. It never guesses or sends a real password. |
| 💰 | **Risk score** | [`exposure-risk-quantification`](skills/exposure-risk-quantification/README.md) turns findings into a 0–100 score, an A–F grade, an estimated loss in dollars and a one-page summary for management. |
| 🔁 | **Regular monitoring** | [`continuous-exposure-monitoring`](skills/continuous-exposure-monitoring/README.md) explains how to schedule repeat scans, compare their results and send an alert when a new finding passes the severity you set. |
| 🤖 | **Autopilot** | [`osint-autopilot`](skills/osint-autopilot/README.md) runs recon from start to an Excel workbook. This includes port scans and path discovery on the target, so run it only on authorized targets. It stops before active exploitation and before touching a domain outside the scope. |

<details>
<summary><b>Research sources and what they need</b></summary>

| Source | What it needs | Cost |
|---|---|---|
| Reddit, Hacker News, Polymarket, GitHub, web | Nothing | Free |
| Careers pages and US patents (company topics), StockTwits (stock and crypto topics) | Nothing | Free |
| YouTube and podcasts | `yt-dlp` | Free |
| arXiv, Techmeme, Digg, News RSS, Yahoo Finance | CLIs installed during first-time setup | Free |
| X | Cookies from a browser signed in to X (Firefox only on Windows and Linux), or `X_BEARER_TOKEN`, `XAI_API_KEY` or `XQUIK_API_KEY` | Free with cookies, paid with an API key |
| TikTok and Instagram | `SCRAPECREATORS_API_KEY`. Without a key they use `yt-dlp` and return fewer results | First 10,000 calls free, then paid |
| Threads, Pinterest, LinkedIn, Meta Ads, Telegram | `SCRAPECREATORS_API_KEY`, then switched on | First 10,000 calls free, then paid |
| Bluesky and Truth Social | A Bluesky app password or `TRUTHSOCIAL_TOKEN` | Free |
| Amazon | `TREG_API_KEY` or the Bright Data CLI | Paid |
| Perplexity | `PERPLEXITY_API_KEY` or `OPENROUTER_API_KEY`, then switched on | Paid |
| dev.to, V2EX, Juejin, Bilibili, Douyin, Weibo, Zhihu, DripStack, Trendshift | Switched on with `INCLUDE_SOURCES` | Free |

Some sources have other options. The full list with settings is in [CONFIGURATION.md](CONFIGURATION.md#source-requirements).

</details>

## How It Works

```mermaid
flowchart LR
    U([You]) --> A[AI agent]
    A --> R[Research skill]
    A --> C[Recon skills]
    R --> S[(Public sources)]
    R --> F[Passive Footprint]
    C --> T[Authorized target]
    S --> L[Summary and report]
    F --> L
    T --> L
```

1. **Write your request.** Name the topic, company or domain you want to know about.
2. **The agent picks a skill.** Questions about a topic use the research skill, and domain checks use the recon skills. If it is not clear that you may test a recon target, the agent asks first.
3. **Collect and rank.** The search runs in parallel on all active sources, then the results are scored. A source that could not be reached is recorded as such, not treated as empty.
4. **Sum up.** The agent writes the result with a link to each source, and you can ask follow-up questions on the same data.

<a name="install"></a>

## Quick Start

**Requirements:** Claude Code or another [Agent Skills](https://agentskills.io) host, and Python 3.12 or newer for the research skill. Node.js 22.20 or newer is needed for Option 2, for X search with browser cookies, and for the extra source CLIs installed during setup. `osint-autopilot` needs more tools, such as `subfinder`, `ffuf` and `nmap` ([full list](skills/osint-autopilot/README.md#usage)).

### Option 1: Claude Code plugin (recommended)

Run inside Claude Code:

```text
/plugin marketplace add Raditya-P/SearchIT
/plugin install searchit@searchit
```

### Option 2: Codex, Cursor, Copilot, Gemini CLI and other hosts

```bash
npx skills add Raditya-P/SearchIT -g
```

The `-g` option installs the skills for all your projects. To install only the research skill, add `--skill searchit-research`.

### Option 3: Manual

```bash
git clone https://github.com/Raditya-P/SearchIT.git
mkdir -p ~/.claude/skills
cp -r SearchIT/skills/* ~/.claude/skills/
```

> [!NOTE]
> Use only one of these on each computer. If the plugin and a manual copy are both installed, the same skill shows up twice.

### First use

The first time you run it, the research skill offers automatic or manual setup, and you can also skip it. If you skip, research still runs with the sources that need no key. By default, reports are saved in `~/Documents/SearchIT-Research` (change this with `SEARCHIT_RESEARCH_MEMORY_DIR`), and API keys in `~/.config/searchit-research/.env`.

> [!IMPORTANT]
> Your research topic is sent to every active source, and some sources use paid API keys. Browser cookies are read only after you agree, and their values are not saved. If your computer has a Gemini, OpenAI, xAI or OpenRouter API key, the topic and excerpts of the results are also sent to one of those providers for ranking. The details are in [SECURITY.md](SECURITY.md#what-the-skill-touches).

## Usage Examples

| Need | Example prompt |
|---|---|
| Topic research | `/searchit-research what people say about using passkeys` |
| Comparison | `/searchit-research Proxmox vs XCP-ng for a homelab` |
| Trending topics | `/searchit-research what is trending in AI agents?` |
| Vendor check | `/searchit-research check the vendor example.com: what are customers saying this month, and can its email domain be spoofed?` |
| Your own domain | `We own example.com. Map its subdomains and check its SPF and DMARC.` |
| Report for management | `Turn these recon findings into a risk score and a one-page summary for the board.` |

In Claude Code, the full name of the plugin command is `/searchit:searchit-research`. The short form above works as long as no other skill has the same name. The recon skills are picked automatically from what you ask.

<details>
<summary><b>Example output of the research engine</b></summary>

Shortened excerpt from a run on 25 December 2026 on the topic `passkeys`, without API keys or cookies, only a `gh` login for GitHub. The agent uses data like this to write the summary. In this run Reddit, Polymarket and web search could not be reached from the network in use, and the engine recorded that.

```text
🌐 searchit-research · passkeys · Nov 25 to Dec 25, 2026 · v5.1.2

1. Ask HN: Is anyone else sick of the relentless push for passkeys?
   2026-12-05 | Hacker News | [11pts, 5cmt] | score:37
   https://news.ycombinator.com/item?id=50775547
4. Passkey blues
   2026-11-27 | Hacker News | [82pts, 106cmt] | score:32
   https://ssg.dev/passkey-blues/

- GitHub: 12 items
- Web: 0 items (unreachable)
- Hacker News: 6 items
- Polymarket: 0 items (unreachable)
- Reddit: 0 items (unreachable)
```

</details>

## Documentation

- [**Research guide**](docs/research/README.md) ([Bahasa Indonesia](docs/research/README.id.md)): sources, installation on different hosts, and data handling.
- [**Recon guide**](docs/recon/README.md): what each skill can do and the workflow from target to report.

<details>
<summary><b>Documents by topic</b></summary>

| Topic | Documents |
|---|---|
| Configuration | [CONFIGURATION.md](CONFIGURATION.md) |
| Security and privacy | [SECURITY.md](SECURITY.md) |
| Recon | [usage.md](docs/recon/usage.md), [architecture.md](docs/recon/architecture.md), [examples/](docs/recon/examples/) |
| Passive Footprint | [company-footprint.md](skills/searchit-research/references/company-footprint.md) |
| Change history | [CHANGELOG.md](CHANGELOG.md) |

</details>

## Development

You need Python 3.12 or newer and [uv](https://docs.astral.sh/uv/).

```bash
uv sync --group dev
uv run pytest
```

## Contributing

Bug reports, questions and pull requests are welcome through [GitHub Issues](https://github.com/Raditya-P/SearchIT/issues). Before you send a change, read [CONTRIBUTING.md](CONTRIBUTING.md). For a security vulnerability, follow [SECURITY.md](SECURITY.md#report-a-vulnerability) and do not open a public issue.

## License and Credits

SearchIT is maintained by [Raditya Pratama](https://github.com/Raditya-P). It combines and modifies two open-source projects made by other people:

| Part | Original project | Author | Original license |
|---|---|---|---|
| Research | [last30days-skill](https://github.com/mvanhorn/last30days-skill) | [Matt Van Horn](https://github.com/mvanhorn) | MIT |
| Recon | [Claude-OSINT](https://github.com/elementalsouls/Claude-OSINT) | [Sachin Sharma](https://github.com/elementalsouls) | MIT for code, CC BY 4.0 for written content |

The changes in SearchIT include renaming, editing, combining both projects into one plugin, and adding the Passive Footprint. SearchIT is not affiliated with either original project and does not speak for their authors.

SearchIT is licensed under the [MIT License](LICENSE), except the written content of the recon skills, which is licensed under [CC BY 4.0](LICENSE-CONTENT). The research skill also includes `bird-search` by Peter Steinberger (MIT) for X search. Full attribution is in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
