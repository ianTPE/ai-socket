[Traditional Chinese README](README.zh-TW.md) · [English website](https://iantpe.github.io/ai-socket/) · [Traditional Chinese website](https://iantpe.github.io/ai-socket/zh-tw/)

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25789427.svg)](https://doi.org/10.5281/zenodo.25789427)

# AI Socket — Looking Back at Today from 2060

[Overview](https://iantpe.github.io/ai-socket/) · [15 Future Cases](https://iantpe.github.io/ai-socket/questions.html) · [18 + 1 Safeguard Boundaries](https://iantpe.github.io/ai-socket/framework.html) · [22 Working Essays](https://iantpe.github.io/ai-socket/essays.html) · [Verification Appendix](https://iantpe.github.io/ai-socket/spec.html)

## Why 2060?

In 1926, [nearly six in ten US homes had electricity](https://www2.census.gov/library/publications/1975/compendia/hist_stats_colonial-1970/hist_stats_colonial-1970p2-chS.pdf#page=17). Plugs from different manufacturers were already largely interchangeable. About 27 years passed between Harvey Hubbell’s 1904 patent for a detachable plug and the widespread use of wall outlets in 1931. The [SPARK Museum traces that transition](https://www.sparkmuseum.org/the-story-of-the-invention-of-the-electrical-plug/).

**What if we gave AI three decades, too?** AI Socket is Ian Chou’s independent research—**not a software product or system under development**. The [home page](index.html) borrows that time span to imagine a 2060 where using an AI agent feels as ordinary as using electricity, then looks back to ask which shared rules and institutional boundaries are worth discussing in 2026. Adoption could be faster, slower or take a different course.

## Why a socket?

You can switch fan brands and keep the socket in your wall. What about switching AI providers? Suppose a five-person firm in Hsinchu, Taiwan, runs your agent. Another company holds your calendar and receipts. If the small firm closes, can you keep your custodian and have a new agent follow up on a partial refund?

Each “socket” marks a boundary of responsibility. The research asks who can act for you, who can store or read records, what evidence can establish and which disputes require contracts, regulators or courts.

## Five questions for 2026, looking back from an imagined 2060

1. **Consent and pre-filtering** — Passkeys and digital signatures prove which account acted, not that a human read the final terms. Today’s conventions rarely distinguish personal approval from an agent answering under a standing rule ([Case 02: coffee invitation](questions.html#coffee)), or record which options an agent quietly excluded before comparing prices ([Socket ⑮](framework.html#socket-15)).
2. **Negotiation and social privacy** — Agent-to-agent protocols exchange tasks, yet people will not expose family medical visits or collapse the social ambiguity between “I’m busy” and “I’d rather not meet” just to book half an hour ([the first private detail](questions.html#first)). Lag between changing one’s mind and canceling an external booking also requires clear circuit breakers ([Socket ⑧](framework.html#socket-08)).
3. **Separating action from custody** — Can you keep your own records or choose an independent custodian? Can you permit storage while withholding permission to read? How can you restore a backup without reviving revoked permissions ([Socket ⑭](framework.html#portability))?
4. **Mid-task handoffs and reconciliation** — Imagine your AI reports that a San Jose hotel booking is refundable up to 72 hours before check-in, yet the hotel’s AI refuses to refund two weeks ahead ([Case 01: hotel refund](questions.html#hotel)), or your AI provider closes halfway through a refund ([Case 06: provider closes](questions.html#handoff)). If no single platform holds both sides’ records, one-sided screenshots cannot settle what was agreed—both parties need selectively disclosable bilateral receipts ([Socket ⑥](framework.html#socket-06)), and a replacement agent needs state confirmation rules so it neither double-charges nor drops a shortfall ([Socket ⑫](framework.html#socket-12)).
5. **Life cycles of people and organizations** — Across decades, people face dementia and death, families share custody, and companies face insolvency, mergers and trust conflicts ([Cases 11–14](questions.html#insolvency-takeover)). Systems need governance succession that blocks stale credentials and hands over bills while keeping personal diaries sealed by default ([Sockets ⑰ and ⑱](framework.html#sockets)), alongside non-AI human channels ([Socket ⑨](framework.html#socket-09)).

## How to read this project

- **[Overview (`index.html`)](index.html)** — The history of the electrical plug and five questions comparing a possible 2060 with 2026 practices.
- **[15 Cases: 2026 First-Gen AI vs. 2060 (`questions.html`)](questions.html#cases)** — Fifteen everyday and organizational comparisons in four groups, each contrasting how first-generation agents like Muse, ChatGPT dot and Grok Bot operate in 2026 with a hypothetical 2060 (hotel refund, coffee invitation, missing folding keyboard, five lunch boxes, airport detour, provider shutdown, stolen AI key, sudden search drop, broken phone at check-in, government closure orders, insolvency takeover, guardianship, death and estate, dual-trust sale, and unapproved meeting room), followed by three directional takeaways plus notes on [custody and timestamping](questions.html#custody), privacy, derived memory and social ambiguity.
- **[18 + 1 Safeguard Boundaries (`framework.html`)](framework.html#sockets)** — Formal definitions of parties and roles treating natural persons and legal entities symmetrically, 18 safeguard boundaries plus a cross-cutting governance framework (+1), six dispute tradeoffs, four dimensions of authority and 48 boundary checks.
- **[22 Working Essays (`essays.html`)](essays.html#contents)** — Three parts of reading guides tracing how the research grew from two private AIs scheduling half an hour to broader questions of memory, inference and governance.

## Verification appendix: logic consistency scratchpads

Three dated verification drafts and one ranking exercise record how the project tests assumptions. Matching Python and JavaScript results show that the programs agree on these inputs. These checks cannot establish which scenarios will occur and do not constitute legal advice.

- **[v0.1 Approval Evidence](spec.html)** ([English source](spec/ai-socket-evidence-verification-v0.1.md) · [Traditional Chinese](spec/ai-socket-evidence-verification-v0.1.zh-TW.md), including the Dec 25, 2026 two-account Muse trial notes in §8) — Separates registered-credential replies from independent confirmation records and flags claims that exceed evidence available at reporting time. Checked against [19 base cases](spec/test-vectors-v0.1.json) plus an [extended set](spec/test-vectors-v0.1-extended.json) of 209 positive cases and 51 malformed inputs.
- **[v0.2 Governance and Succession](spec-v02.html)** ([English source](spec/ai-socket-governance-and-succession-v0.2.md) · [Traditional Chinese](spec/ai-socket-governance-and-succession-v0.2.zh-TW.md) · [47-case stress test](docs/architecture-stress-test.md) · [subtraction report](docs/test-vector-subtraction-analysis.md)) — Tests principal status changes (insolvency, guardianship, death, merger, trustee replacement), multi-signer thresholds and conflicted signers for Sockets ⑰ and ⑱. Checked against [125 positive cases and 76 malformed inputs](spec/test-vectors-v0.2.json), plus an [extended set](spec/test-vectors-v0.2-extended.json) of 1,081 positive cases and 214 malformed inputs.
- **[v0.3 Data Custody and Portability](spec-v03.html)** ([English source](spec/ai-socket-data-custody-and-portability-v0.3.md) · [Traditional Chinese](spec/ai-socket-data-custody-and-portability-v0.3.zh-TW.md)) — Tests separation among storing, reading, using and presenting data, ensuring backup recovery does not revive revoked grants, comparing recovered versions against last confirmed deposits, and flagging disclosed common control across [53 positive cases and 30 malformed inputs](spec/test-vectors-v0.3.json).
- **[Ranking Exercise (`lab.html`)](lab.html#ranking)** — Exhaustively enumerates 81 scoring combinations on four photography classes to illustrate candidate filtering and inference-adoption toggles without network calls.
- **Additional working notes in `docs/`** — Earlier December 2026 reasoning notes and offline scripts exploring custodian migration under a 30-year horizon ([`docs/portability-2056.md`](docs/portability-2056.md)), cross-agent refund continuity ([`docs/agent-continuity-v0.4.md`](docs/agent-continuity-v0.4.md)) and approval-prompt fatigue ([`docs/limits-that-stay-on.md`](docs/limits-that-stay-on.md)).

Run individual scratchpad verifiers offline with Python 3 or Node.js:

```sh
python3 -B spec/verify.py && python3 -B spec/verify.py spec/test-vectors-v0.1-extended.json
python3 -B spec/verify_v02.py && python3 -B spec/verify_v02.py spec/test-vectors-v0.2-extended.json
python3 -B spec/verify_v03.py
node spec/verify.mjs && node spec/verify_v02.mjs && node spec/verify_v03.mjs
```

## Local preview

Open `index.html` or `zh-tw/index.html` directly, or serve the site locally under the GitHub Pages subpath using only the Python 3 standard library:

```sh
python3 tools/preview.py
```

Visit [English](http://127.0.0.1:8000/ai-socket/) or [Traditional Chinese](http://127.0.0.1:8000/ai-socket/zh-tw/). Stop with Ctrl+C, or pass `--port 8080` if port 8000 is busy. The server listens only on localhost and serves an explicit file list.

| Path | Contents |
| --- | --- |
| `index.html` | History of the plug, five questions comparing 2060 with 2026, the socket boundary metaphor, and reading entry points |
| `questions.html` | Fifteen “2026 first-gen AI (Muse / dot / Grok Bot) vs. 2060” side-by-side comparisons in four groups with three directional takeaways per case, plus custody, timestamping, privacy, derived memory and social ambiguity |
| `framework.html` | Symmetric role definitions, five governance domains, 18 safeguard boundaries + 1 governance framework, six dispute tradeoffs, four authority dimensions and 48 checks |
| `essays.html` | Three parts and 22 working essay guides (`#essay-01` through `#essay-22`) |
| `spec.html`, `spec-v02.html`, `spec-v03.html` | Footer verification appendix: v0.1 Approval Evidence (11 sections), v0.2 Governance and Succession (12 sections), and v0.3 Data Custody and Portability (9 sections) |
| `lab.html`, `assets/lab.js` | Footer ranking exercise: candidate filtering, inference-adoption toggle, and 81-case ranking enumeration |
| `assets/cases.js` | Redirects legacy home page case bookmarks (`index.html#case-01` through `#case-14`, `#case-picker` and `#records`) to `questions.html` |
| `zh-tw/` | Complete Traditional Chinese editions of all eight HTML pages |
| `assets/site.css`, `assets/mark.svg`, `assets/hero.webp` | Shared responsive and print styles, mark, and editorial illustration |

Both editions use local assets and relative links with no build step, external packages, model calls, database writes or tracking scripts. All pages remain readable with JavaScript disabled.

## Verification

```sh
python3 -B tools/check.py
```

This offline check exercises the preview server in memory across all 16 pages, verifies the four-item main menu (`NAV_PAGES`), bidirectional language switches, links, anchors, assets, and the 18 + 1 boundary index, compares all three verification appendix pages in both languages word for word against their Markdown sources, checks the four case groups, all fifteen cases and legacy bookmark redirects, ensures socket links match their formal names on `framework.html`, enumerates the ranking exercise combinations independently, and runs `spec/verify.py`, `spec/verify_v02.py` and `spec/verify_v03.py` across all five vector files (1,487 positive cases and 371 malformed inputs). External URLs are checked for HTTPS and allowed domains without network requests.

## Publishing to GitHub Pages

In `ianTPE/ai-socket`, keep sources, research notes and tools on `main`, and publish the static website separately from `gh-pages`.

1. Verify and commit changes on `main`. Copy the eight root HTML pages, the eight pages under `zh-tw/`, `assets/` and `.nojekyll` to the root of `gh-pages`, review the diff, and push.
2. In **Settings -> Pages -> Deploy from a branch**, select `gh-pages` and `/ (root)`.
3. After deployment, test both homepages, language switches, images, and links to `questions.html#dual-trust`, `framework.html#adoption`, `essays.html#essay-22`, `lab.html#ranking`, `spec.html#section-11`, `spec-v02.html#section-12` and `spec-v03.html#section-9` in both languages. Preserve relative paths and existing anchors so shared links keep working.

## Independent research & license

**Independent personal research:** AI Socket was conceived and written independently by Ian Chou (`ianTPE`) in December 2026 without funding, resources or direction from any employer, client or institution, and does not represent the views or assets of any current or future employer.

**Permanent archive (`v2026.12`):** [DOI: 10.5281/zenodo.25789427](https://doi.org/10.5281/zenodo.25789427) (archived on Zenodo on December 30, 2026).

Copyright (c) 2026 Ian Chou (ianTPE). AI Socket Original Research. Released for public reading and citation under [CC BY-NC-ND 4.0](LICENSE) (Creative Commons Attribution-NonCommercial-NoDerivatives 4.0 International; commercial use and derivative works reserved).
