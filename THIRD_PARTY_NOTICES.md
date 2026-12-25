# Third-party notices

SearchIT is maintained by [Raditya Pratama](https://github.com/Raditya-P). It merges
renamed and modified copies of two open-source projects and adds its own changes:

| Part of this repository | Original project | Original author | Original licence |
|---|---|---|---|
| Research skill, engine, MCP server, Rust accelerator, and their docs and tests | [`last30days-skill`](https://github.com/mvanhorn/last30days-skill) | Matt Van Horn and contributors | MIT |
| Nine recon skills, and their docs, scripts and tests | [`Claude-OSINT`](https://github.com/elementalsouls/Claude-OSINT) | Sachin Sharma (`elementalsouls`) and contributors | Code: MIT. Content: CC BY 4.0 |

SearchIT is not affiliated with, sponsored by, or endorsed by either project, their
authors, or any tool or service named in this repository.

## Which licence covers which file

**Creative Commons Attribution 4.0 International (CC BY 4.0)**, full text in
[LICENSE-CONTENT](LICENSE-CONTENT), covers the recon content:

- Every `*.md` file in the nine recon skill folders: `skills/osint-methodology/`,
  `skills/offensive-osint/`, `skills/org-attack-surface/`, `skills/email-domain-security/`,
  `skills/exposure-risk-quantification/`, `skills/continuous-exposure-monitoring/`,
  `skills/cloud-saas-exposure/`, `skills/identity-provider-recon/` and `skills/osint-autopilot/`.
  This includes the wordlists, regex catalogs, dork lists and severity tables written inside them.
- The wordlist `skills/osint-autopilot/scripts/wordlist.txt`.
- Everything in `docs/recon/`.
- `tests/recon/smoke-test-prompts.md`.
- Two more Markdown files that came from the same project: `CODE_OF_CONDUCT.md` and
  `.claude/skills/run-searchit-recon/SKILL.md`.

**MIT**, full text in [LICENSE](LICENSE), covers everything else. That includes the
research skill in `skills/searchit-research/` with its Markdown files, and all source code
in the recon folders (`*.py`, `*.sh` and other source files). The original MIT copyright
notices below stay in force for the parts they cover.

## last30days-skill (MIT)

The research half is derived from `last30days-skill`
(<https://github.com/mvanhorn/last30days-skill>). The people who built it are listed in
[CONTRIBUTORS.md](CONTRIBUTORS.md).

```
MIT License

Copyright (c) 2026 Matt Van Horn

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

## Claude-OSINT (MIT for code, CC BY 4.0 for content)

The recon half is derived from `Claude-OSINT`
(<https://github.com/elementalsouls/Claude-OSINT>).

### Code

```
MIT License

Copyright (c) 2026 Sachin Sharma

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

### Content

- **Attribution:** based on `Claude-OSINT` by Sachin Sharma
  (<https://github.com/elementalsouls/Claude-OSINT>), licensed under
  [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
- **Changes made (Raditya Pratama, 2026):** renamed the project, moved the documents to
  `docs/recon/` and the tests to `tests/recon/`, removed the sponsor section, replaced the
  banner, corrected file paths, install commands and counts, and marked the original
  project's own quality estimates as such.

To reuse the recon content, credit Sachin Sharma / Claude-OSINT, link to the licence, and
say what you changed. If you start from this copy, also mention SearchIT.

### Used inside the research skill

`skills/searchit-research/references/company-footprint.md` and
`skills/searchit-research/scripts/lib/footprint.py` adapt the email spoofability verdict
logic of `skills/email-domain-security/SKILL.md`, by Sachin Sharma, from `Claude-OSINT`,
used under CC BY 4.0. Changes made: rewritten as a short research reference and as Python
code. The rest of both files is MIT.

## bird-search (MIT, vendored)

`skills/searchit-research/scripts/lib/vendor/bird-search/` is a vendored copy of the
`bird-search` X client. Its licence file is kept next to the code in
[`LICENSE`](skills/searchit-research/scripts/lib/vendor/bird-search/LICENSE).

```
MIT License

Copyright (c) 2025 Peter Steinberger

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

## Tools referenced by name, not bundled

You or the optional first-run setup install these separately. They are not part of this
repository and have their own licences:

- `@mvanhorn/printing-press-library` and `@mvanhorn/printing-press` (npm), which install
  optional command-line tools such as `digg-pp-cli`, `arxiv-pp-cli`, `news-rss-pp-cli`,
  `yahoo-finance-pp-cli` and `trustpilot-pp-cli`.
- [`agentcookie`](https://github.com/mvanhorn/agentcookie), an optional browser-cookie helper.
- `yt-dlp`, Python, Node.js, Go and Rust.
- The third-party APIs, tools and wordlists named in [CONFIGURATION.md](CONFIGURATION.md)
  and in the recon skills.

## Inspirations

`Claude-OSINT` names these projects as sources of ideas. None of them is bundled here:

- [SnailSploit/offensive-checklist](https://github.com/SnailSploit/offensive-checklist), the
  base of its v1.x methodology
- [Bellingcat's Online Investigations Toolkit](https://www.bellingcat.com/resources/2024/09/24/bellingcat-online-investigations-toolkit/)
- [IntelTechniques](https://inteltechniques.com/tools/)
- [OSINT Framework](https://osintframework.com/)
