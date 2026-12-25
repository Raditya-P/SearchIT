![SearchIT Recon banner](assets/banner.png)

# SearchIT Recon

> The recon half of [SearchIT](../../README.en.md): **8 Claude skills** plus the `osint-autopilot` wrapper · 78 recon capabilities · 80 secret-regex patterns · 81 dorks · 9 read-only credential validators · 32 attack-path templates · about 10,000 lines of Markdown. Drop-in `SKILL.md` files for authorized red-team and bug-bounty recon.

The nine recon skills and these docs are based on **[Claude-OSINT](https://github.com/elementalsouls/Claude-OSINT)** by **Sachin Sharma** (`elementalsouls`). [Raditya Pratama](https://github.com/Raditya-P) maintains this modified copy. Credits and licences: [THIRD_PARTY_NOTICES.md](../../THIRD_PARTY_NOTICES.md).

---

## What is this?

SearchIT Recon is a library of skills for the [Claude skills system](https://docs.claude.com/en/docs/claude-code/skills). Each skill is a structured `SKILL.md` file that primes Claude with expert-level methodology for one part of the offensive recon problem.

**The core pair — the recon backbone:**

- **`osint-methodology`** - *how to think.* Strategic + procedural. Asset-graph discipline, severity rubric, time budgeting, identity-fabric mapping, deliverable templates.
- **`offensive-osint`** - *what to reach for.* Tactical arsenal. Probe paths, regexes, payloads, scoring rules, curl one-liners, tool URLs.

**Six organization-grade depth skills — enterprise-scale attack-surface reasoning the core pair doesn't carry:**

- **`org-attack-surface`** - legal entity → owned footprint (GLEIF org-tree, org-first RIR "dark netblock" recall, ASN hyperscaler-scope guard). Discover-only.
- **`email-domain-security`** - composite spoofability verdict (envelope vs header-From; SPF `-all` alone ≠ spoof-proof) + SPF supply-chain analysis.
- **`exposure-risk-quantification`** - FAIR 0–100 + A–F risk score, $-denominated loss model, board one-pager, ownership/proof honesty caps.
- **`continuous-exposure-monitoring`** - re-scan/diff loop + CTI/ransomware chatter + finding-lifecycle FP discipline + durable alert outbox.
- **`cloud-saas-exposure`** - bucket ownership-gated severity + offline AWS account-ID decode + dependency-confusion confirmation + K8s/CI fingerprint.
- **`identity-provider-recon`** - tenant/federation mapping + pre-auth user-enumeration oracle + name×pattern login synthesis, with a hard enumeration boundary.

**One wrapper:**

- **`osint-autopilot`** - runs the collection scripts for one domain end to end, including HTTP probes, `ffuf` content discovery and a time-limited `nmap` port scan, and writes an XLSX workbook. It orchestrates the skills above, so the "8 skills" count leaves it out.

The Claude-OSINT author reports 56 of 56 passes on the project's own 56-prompt self-evaluation and estimates 85 to 90% coverage of what a practitioner needs in the recon phase. Claude graded those runs itself, and SearchIT has not repeated or independently checked them. See [coverage.md](coverage.md).

---

## Structure

```
SearchIT/
├── skills/
│   ├── osint-methodology/SKILL.md              # how to think (520 lines)
│   ├── offensive-osint/
│   │   ├── SKILL.md                            # what to reach for (4,735 lines)
│   │   ├── scripts/secret_scan.py              # stdlib-only 80-pattern secret scanner
│   │   └── scripts/h1_reference.py             # HackerOne disclosed-reports lookup
│   ├── org-attack-surface/SKILL.md             # legal entity → owned footprint (1,063 lines)
│   ├── email-domain-security/SKILL.md          # spoofability + SPF supply chain (608 lines)
│   ├── exposure-risk-quantification/SKILL.md   # FAIR $ risk score + board one-pager (750 lines)
│   ├── continuous-exposure-monitoring/SKILL.md # re-scan/diff + CTI chatter (817 lines)
│   ├── cloud-saas-exposure/SKILL.md            # cloud + supply-chain depth (809 lines)
│   ├── identity-provider-recon/SKILL.md        # tenant/federation + user-enum (1,003 lines)
│   ├── osint-autopilot/                        # end-to-end wrapper: SKILL.md (94 lines) + scripts/
│   └── searchit-research/                      # the research skill, not part of recon
├── docs/recon/                                 # this file · architecture · coverage · installation · usage
│   ├── examples/                               # 4 end-to-end engagement walk-throughs
│   └── assets/banner.png
├── scripts/recon/                              # doc-count check, identifier leak guard, sync helper
└── tests/recon/
    ├── smoke-test-prompts.md                   # 56-prompt self-evaluation
    ├── test_findings_gen.py                    # rules-engine test for osint-autopilot
    └── fixtures/                               # recorded evidence for that test
```

Each recon skill directory is self-contained (its own `SKILL.md` + `README.md`). Drop into `~/.claude/skills/` and Claude auto-triggers on relevant phrases.

---

## Skill Index

78 capabilities across 13 domains. Pick a domain to drill in.

### Organization-Grade Depth

The six skills that lift the library from single-target recon to enterprise attack-surface reasoning.

| Capability | Skill |
|---|---|
| Legal-entity → owned-footprint attribution (GLEIF org-tree by exact LEI · EDGAR / OpenCorporates / Wikidata · reverse-WHOIS · crt.sh `?O=` · org-first RIR "dark netblock" recall · ASN hyperscaler-scope guard · discover-only) | org-attack-surface |
| Composite email spoofability verdict (envelope vs header-From · SPF `-all` ≠ spoof-proof · only DMARC governs) + SPF supply-chain (RFC 7208 >10-lookup PermError · dead-include takeover) | email-domain-security |
| FAIR risk quantification (0–100 + A–F score · $-loss IBM/Ponemon per-record bands · board one-pager · ownership/proof demotion cap) | exposure-risk-quantification |
| Continuous exposure monitoring (baseline → re-scan → diff → threshold alert · CTI / ransomware-leak-site chatter · finding-lifecycle FP discipline · durable alert outbox) | continuous-exposure-monitoring |
| Cloud & supply-chain depth (bucket ownership-gated severity · offline AWS account-ID base32 decode · dependency-confusion confirmation · K8s / CI control-plane fingerprint) | cloud-saas-exposure |
| Identity-provider recon (domain→tenant + federation map · pre-auth user-enumeration oracle · name×pattern login synthesis · hard enumeration boundary) | identity-provider-recon |

### Reconnaissance & Asset Discovery

| Capability | Skill |
|---|---|
| 6-stage external recon pipeline + time-budget profiles (1h / 4h / 1d / 1w) | methodology |
| Subdomain-source stack (crt.sh + 7-source fallback chain when crt.sh 502s) | arsenal |
| Common-prefix subdomain sweep (100+ ordered prefixes, PowerShell + bash) | arsenal |
| Wayback CDX deep mining + legacy-app pivot (.asp/.php/.jsp/.cfm) | arsenal |
| WHOIS / RDAP / historical-WHOIS + reverse-WHOIS pivots | arsenal |
| Public records (OpenCorporates · SEC EDGAR · GSXT · Rusprofile · Companies House) | arsenal |
| Bulk IP → ASN (Cymru / RIPEstat / bgp.tools) | arsenal |

### Identity & SSO Mapping

| Capability | Skill |
|---|---|
| Microsoft Entra (Azure AD) tenant fingerprint + GUID extraction | arsenal |
| M365 deep enum (Teams federation · SharePoint · OneDrive · OAuth · device-code phishing) | arsenal |
| Autodiscover IP correlation (passive M365 confirm even when MX wrapped by Mimecast/Proofpoint) | arsenal |
| Okta tenant slug + `/api/v1/authn` user-enum | arsenal |
| ADFS fingerprint + mex endpoint | arsenal |
| Google Workspace OIDC discovery | arsenal |
| Generic OIDC (Auth0 · Keycloak · Ping · OneLogin · Duo) | arsenal |
| SAML metadata (5 paths) | arsenal |
| AWS account-ID extraction from headers + ARN regex | arsenal |

### Web Application Attack Surface

| Capability | Skill |
|---|---|
| Swagger / OpenAPI discovery (27 paths) | arsenal |
| GraphQL discovery + introspection POST body (13 paths) | arsenal |
| GraphQL field-suggestion enum (when introspection disabled) + alias batching + depth bypass | arsenal |
| Always-on HTTP checks (15 paths: .git/.env/actuator/heapdump/etc.) | arsenal |
| Missing security header audit (HSTS/CSP/XFO/etc.) | arsenal |
| Endpoint extraction regex tiers (3 tiers) | arsenal |
| Endpoint interest score (0–100 rubric) | arsenal |
| JS deep analysis · sourcemap leakage · internal-host regex | arsenal |
| Subdomain takeover fingerprints (27 providers) | arsenal |

### Cloud & Container

| Capability | Skill |
|---|---|
| Cloud bucket arsenal (S3 / GCS / Azure · 6 prefixes × 15 suffixes × 47 stems) | arsenal |
| Cloud-native fingerprints (Lambda URLs · Cloud Run · Azure Functions · Vercel · Netlify · Workers) | arsenal |
| Kubernetes / etcd / kubelet / Docker exposure (11 services with ports + probes) | arsenal |
| Container registry leak hunting (Docker Hub · Quay · GHCR · ECR · GCR · ACR) | arsenal |
| CI/CD platform exposure (Jenkins · GitLab · TeamCity-KEV · Argo CD · Spinnaker · CircleCI) | arsenal |

### Secret & Credential Hunting

| Capability | Skill |
|---|---|
| 80-pattern secret-regex catalog (48 core + 32 provider-expansion) — §17 ↔ `secret_scan.py` ↔ §48 kept byte-identical | arsenal |
| Modern AI API keys (Anthropic / OpenAI / HuggingFace / Cloudflare) | arsenal |
| Package-registry & provider tokens (npm / PyPI / Docker Hub / GitLab / Stripe / Shopify / Atlassian / +25 more) | arsenal |
| GitHub code-search dorks (13 templates) | arsenal |
| 9 read-only credential validators (Postman / AWS / GitHub / Slack / Anthropic / OpenAI / npm / Atlassian / DataDog) | arsenal |
| Post-discovery enumeration workflows (IAM enum · repo enum · workspace enum · JWT triage) | arsenal |
| `secret_scan.py` runnable helper (stdlib-only, JSONL output) | arsenal |
| `h1_reference.py` — HackerOne disclosed-reports reference agent (no API key, top-voted / top-bounty / keyword / program filter) | arsenal |
| 81-dork corpus across 9 categories | arsenal |

### Breach Intelligence

| Capability | Skill |
|---|---|
| HudsonRock Cavalier direct API (free; FYI: web-UI wraps a public JSON endpoint) | arsenal |
| Domain-level breach severity mapping | arsenal |
| `SSO_EXPOSURE` finding + legacy-mail-decommissioned escalation pattern | arsenal |
| Breach × identity correlation (HudsonRock + HIBP + DeHashed + IntelX) | methodology |

### Vendor & Edge-Appliance Fingerprinting

| Capability | Skill |
|---|---|
| Citrix Netscaler · F5 BIG-IP · Pulse Secure / Ivanti · FortiGate | arsenal |
| PaloAlto GlobalProtect · Cisco AnyConnect · VMware vCenter / ESXi / Horizon | arsenal |
| Microsoft Exchange OWA (ProxyShell / ProxyLogon / ProxyNotShell) | arsenal |
| KEV CVE enrichment + EPSS scoring + Metasploit availability | arsenal |
| WAF / CDN bypass + origin discovery (8 techniques) | methodology, arsenal |

### Email Security

| Capability | Skill |
|---|---|
| SPF / DMARC / DKIM / BIMI / MTA-STS / TLS-RPT / DNSSEC audit (bash + PowerShell) | arsenal |
| DMARC reporting-vendor inference (Kratikal / dmarcian / Valimail / Agari / EasyDMARC) | arsenal |
| TXT verification token catalog (35+ SaaS tenants) | arsenal |
| MX → IdP / mail-host inference | arsenal |

### Human Intelligence

| Capability | Skill |
|---|---|
| LinkedIn employee enumeration (P0–P5 role tiers · sock-puppet hygiene) | arsenal |
| Job posting tech-stack analysis (Lever · Greenhouse · AshbyHQ · Workable) | arsenal |
| Slack / Discord / Telegram / Mattermost workspace discovery | arsenal |
| Sat imagery for physical recon (Google Earth · NearMap · Sentinel Hub) | arsenal |
| Email-pattern inference (8 templates) | arsenal |

### Supply Chain

| Capability | Skill |
|---|---|
| Package-registry leak hunting (npm · PyPI · RubyGems · Cargo · Packagist · NuGet · Maven) | arsenal |
| Typosquat surveillance | arsenal |
| Postman public-workspace search (verified endpoint) | arsenal |
| Stack Exchange OSINT sweep (8 sites) | arsenal |

### Reporting & Deliverables

| Capability | Skill |
|---|---|
| Findings rubric (CRITICAL/HIGH/MED/LOW/INFO + escalation) | methodology |
| Severity decision matrix (95 worked examples) | arsenal |
| Attack-path hint patterns (32 templates) | arsenal |
| Bug-bounty submission templates (HackerOne / Bugcrowd / Intigriti) | methodology |
| Client deliverable templates (exec summary · risk-translation matrix · cadence) | methodology |
| Reproduction package | methodology |

### Sector-Specific

| Capability | Skill |
|---|---|
| Healthcare (DICOM · HL7 v2 · FHIR · Epic / Cerner / Allscripts) | arsenal |
| Finance (SWIFT · FIX · Bloomberg · Temenos / Finacle / FIS / Fiserv) | arsenal |
| ICS / SCADA (Modbus · BACnet · Siemens S7 · DNP3 · EtherNet/IP) | arsenal |
| IoT (MQTT · CoAP · UPnP · Hikvision / Dahua DVRs) | arsenal |
| Government (`.gov` / `.mil` · FedRAMP · FISMA · CUI · SAM.gov) | arsenal |

---

## Capability Map

Eight skills, thirteen capability domains — the core recon pair plus six organization-grade depth skills. Drill into the [Skill Index](#skill-index) above for concrete sub-capabilities.

```mermaid
%%{init: {'theme':'base', 'themeVariables': {'primaryColor':'#1e293b','primaryTextColor':'#f1f5f9','primaryBorderColor':'#475569','lineColor':'#94a3b8'}}}%%
flowchart LR
    Root(["🦅 SearchIT Recon"])

    Root --> Core["🎯 Core recon pair"]
    Root --> Depth["🏢 Organization-grade depth"]

    Core --> M["📘 osint-methodology<br/><i>how to think</i>"]
    Core --> A["🛠️ offensive-osint<br/><i>what to reach for</i>"]

    Depth --> O["🏢 org-attack-surface<br/><i>entity → footprint</i>"]
    Depth --> E["✉️ email-domain-security<br/><i>spoofability + SPF chain</i>"]
    Depth --> R["📊 exposure-risk-quantification<br/><i>FAIR $ score</i>"]
    Depth --> CM["🔁 continuous-exposure-monitoring<br/><i>watch + diff + chatter</i>"]
    Depth --> CL["☁️ cloud-saas-exposure<br/><i>cloud + supply-chain</i>"]
    Depth --> ID["🪪 identity-provider-recon<br/><i>tenant + user-enum</i>"]

    M --> M1[Recon Pipeline]
    M --> M2[Asset Graph]
    M --> M3[Identity Fabric]
    M --> M4[Findings Rubric]
    M --> M5[Reporting Templates]
    M --> M6[OpSec & Detectability]

    A --> A1[Probe Wordlists]
    A --> A2[Vendor Fingerprints]
    A --> A3[Cloud · K8s · CI-CD]
    A --> A4[Secret Catalog]
    A --> A5[Read-Only Validators]
    A --> A6[Email Security]
    A --> A7[Human Intel]
    A --> A8[Sector Notes]

    style Root fill:#dc2626,stroke:#7f1d1d,color:#fff
    style M fill:#1e293b,stroke:#475569,color:#f1f5f9
    style A fill:#7c2d12,stroke:#9a3412,color:#fef3c7
    style M1 fill:#0f172a,stroke:#334155,color:#cbd5e1
    style M2 fill:#0f172a,stroke:#334155,color:#cbd5e1
    style M3 fill:#0f172a,stroke:#334155,color:#cbd5e1
    style M4 fill:#0f172a,stroke:#334155,color:#cbd5e1
    style M5 fill:#0f172a,stroke:#334155,color:#cbd5e1
    style M6 fill:#0f172a,stroke:#334155,color:#cbd5e1
    style A1 fill:#1c1917,stroke:#44403c,color:#fed7aa
    style A2 fill:#1c1917,stroke:#44403c,color:#fed7aa
    style A3 fill:#1c1917,stroke:#44403c,color:#fed7aa
    style A4 fill:#1c1917,stroke:#44403c,color:#fed7aa
    style A5 fill:#1c1917,stroke:#44403c,color:#fed7aa
    style A6 fill:#1c1917,stroke:#44403c,color:#fed7aa
    style A7 fill:#1c1917,stroke:#44403c,color:#fed7aa
    style A8 fill:#1c1917,stroke:#44403c,color:#fed7aa
    style Core fill:#334155,stroke:#475569,color:#f1f5f9
    style Depth fill:#134e4a,stroke:#0f766e,color:#ccfbf1
    style O fill:#042f2e,stroke:#115e59,color:#99f6e4
    style E fill:#042f2e,stroke:#115e59,color:#99f6e4
    style R fill:#042f2e,stroke:#115e59,color:#99f6e4
    style CM fill:#042f2e,stroke:#115e59,color:#99f6e4
    style CL fill:#042f2e,stroke:#115e59,color:#99f6e4
    style ID fill:#042f2e,stroke:#115e59,color:#99f6e4
```

---

## Engagement Flow

```mermaid
%%{init: {'theme':'base', 'themeVariables': {'primaryColor':'#1e293b','primaryTextColor':'#f1f5f9','primaryBorderColor':'#475569','lineColor':'#94a3b8'}}}%%
flowchart TD
    A["🎯 Target authorized<br/><i>RoE / BB scope / ASM contract</i>"] --> B[methodology<br/>scope check]
    B --> C[methodology<br/>6-stage pipeline]

    C --> D1["🔍 Stage 1<br/>Seed Discovery"]
    C --> D2["🌐 Stage 2<br/>Asset Expansion"]
    C --> D3["📊 Stage 3<br/>Enrichment"]
    C --> D4["⚠️ Stage 4<br/>Exposure Analysis"]
    C --> D5["📋 Stage 5-6<br/>Converge + Report"]

    D1 --> E1[DNS catalog · WHOIS / RDAP<br/>public records<br/><b>org-attack-surface</b><br/>entity → owned footprint]
    D2 --> E2[subdomain stack<br/>prefix sweep<br/>Wayback CDX]
    D3 --> E3[vendor fingerprint · infra OSINT<br/><b>identity-provider-recon</b> tenant/enum<br/><b>email-domain-security</b> spoofability]
    D4 --> E4[secret catalog · HTTP checks<br/>breach × identity · validators<br/><b>cloud-saas-exposure</b> buckets/acct-id/dep-confusion]
    D5 --> E5[severity rubric · BB submission<br/><b>exposure-risk-quantification</b> FAIR $ + board<br/><b>continuous-exposure-monitoring</b> re-scan/diff]

    E1 --> F[methodology<br/>asset graph]
    E2 --> F
    E3 --> F
    E4 --> G["📋 Findings<br/>severity + confidence + evidence"]
    E5 --> H["📦 Deliverable<br/>exec summary · $ risk · repro package"]

    F --> G

    style A fill:#3b82f6,color:#fff
    style B fill:#7c2d12,color:#fef3c7
    style C fill:#1e293b,color:#f1f5f9
    style F fill:#7c3aed,color:#fff
    style G fill:#dc2626,color:#fff
    style H fill:#14532d,color:#dcfce7
```

---

## Usage

### With Claude Code

As a plugin. This installs the whole repository, so you get the research skill as well:

```
/plugin marketplace add Raditya-P/SearchIT
/plugin install searchit@searchit
```

As plain skill folders, recon only:

```bash
# Install all 8 skills plus the osint-autopilot wrapper (one-time, after clone)
git clone https://github.com/Raditya-P/SearchIT.git
cd SearchIT
mkdir -p ~/.claude/skills
cp -r skills/{osint-methodology,offensive-osint,org-attack-surface,email-domain-security,exposure-risk-quantification,continuous-exposure-monitoring,cloud-saas-exposure,identity-provider-recon,osint-autopilot} ~/.claude/skills/
ls ~/.claude/skills/
```

`cp -r skills/* ~/.claude/skills/` works too, but it also copies `searchit-research`, the research skill.

Then, in any Claude Code session, ask an OSINT question — the skills auto-load and each triggers on its own relevant phrases. Install only the core pair (`osint-methodology` + `offensive-osint`) if you want the recon backbone without the org-grade depth skills. More options: [installation.md](installation.md).

### One skill, one session

```bash
# Load a single skill as extra system prompt for this session only
claude --append-system-prompt-file skills/offensive-osint/SKILL.md
```

### Manual (Claude.ai / Claude API)

Paste the contents of any `SKILL.md` into a Project's system prompt or prepend it to your conversation. Every skill is plain Markdown, so it also works as a cheat-sheet without Claude.

---

## Authorization

These skills are intended for assets you **own** or have **written authorization to assess** (red-team rules of engagement, bug-bounty in-scope assets, ASM contracts).

All eight skills include a soft scope-check when you ask Claude to act against an unverified third-party target, and the depth skills carry explicit hard-boundary sections (e.g. identity-provider-recon ends at user *enumeration* — never password spray or credential submission; cloud-saas-exposure decodes an AWS account ID offline but never calls AWS APIs with it). They explicitly **exclude** active exploitation, post-exploitation, credential submission, token forging/replay, malware development, and other activities beyond OSINT-driven reconnaissance. See [the recon section of `SECURITY.md`](../../SECURITY.md#recon-skills) for the full posture.

---

## Documentation

| Doc | Contents |
|---|---|
| [`architecture.md`](architecture.md) | Design philosophy · asset-graph model · confidence/severity/detectability models · sidecar coordination · diagrams |
| [`coverage.md`](coverage.md) | The original author's coverage estimates by archetype + engagement phase |
| [`installation.md`](installation.md) | Symlink installs and multi-environment install patterns |
| [`usage.md`](usage.md) | Trigger-phrase reference and prompt templates |
| [`examples/`](examples/) | 4 end-to-end engagement walk-throughs (quick recon · bug-bounty · M365 deep · secret hunting) |
| [`tests/recon/smoke-test-prompts.md`](../../tests/recon/smoke-test-prompts.md) | 56-prompt self-evaluation suite |
| [`CHANGELOG.md`](CHANGELOG.md) | Claude-OSINT version history up to the SearchIT merge |
| [`CONTRIBUTING.md`](CONTRIBUTING.md) | Pull-request guidelines |

---

## About

Claude-OSINT describes itself as external attack-surface tradecraft written down as Claude skills. It does not depend on any ASM, ticketing, or asset-graph platform. SearchIT keeps that content, with corrected paths and counts, next to its research skill.

**Original author:** Sachin Sharma, [elementalsouls](https://github.com/elementalsouls), [Claude-OSINT](https://github.com/elementalsouls/Claude-OSINT)

**Maintainer of this copy:** [Raditya Pratama](https://github.com/Raditya-P)

**Original framework (v1.x):** [SnailSploit/offensive-checklist](https://github.com/SnailSploit/offensive-checklist)

**Inspired by:** [Bellingcat's Online Investigations Toolkit](https://www.bellingcat.com/resources/2024/09/24/bellingcat-online-investigations-toolkit/)
· [IntelTechniques](https://inteltechniques.com/tools/)
· [OSINT Framework](https://osintframework.com/)

**Tool inventory:**
[ProjectDiscovery](https://github.com/projectdiscovery)
· [Six2dez reconftw](https://github.com/six2dez/reconftw)
· [SecLists](https://github.com/danielmiessler/SecLists)
· [Assetnote Wordlists](https://wordlists.assetnote.io/)

## License

Two licences apply, split by path:

- **[CC BY 4.0](../../LICENSE-CONTENT)**: the `*.md` files of the nine recon skills with the wordlists, regex catalogs and rubrics in them, `skills/osint-autopilot/scripts/wordlist.txt`, everything in `docs/recon/`, and `tests/recon/smoke-test-prompts.md`.
- **[MIT](../../LICENSE)**: all recon source code (`*.py`, `*.sh`) and the rest of SearchIT.

You may reuse the content, also commercially, if you credit **Sachin Sharma / [Claude-OSINT](https://github.com/elementalsouls/Claude-OSINT)**, link to the licence, and say what you changed. If you start from this copy, also mention [SearchIT](https://github.com/Raditya-P/SearchIT). The full notices are in [THIRD_PARTY_NOTICES.md](../../THIRD_PARTY_NOTICES.md).
