[Traditional Chinese README](README.zh-TW.md) · [English website](https://iantpe.github.io/ai-socket/) · [Traditional Chinese website](https://iantpe.github.io/ai-socket/zh-tw/)

# AI Socket

[Cases and questions](https://iantpe.github.io/ai-socket/questions.html) · [Architecture](https://iantpe.github.io/ai-socket/framework.html) · [Interactive lab](https://iantpe.github.io/ai-socket/lab.html) · [Evidence Spec v0.1](https://iantpe.github.io/ai-socket/spec.html) · [Governance and Succession v0.2](https://iantpe.github.io/ai-socket/spec-v02.html) · [Data Custody and Portability v0.3](https://iantpe.github.io/ai-socket/spec-v03.html) · [Essay guides](https://iantpe.github.io/ai-socket/essays.html)

AI Socket is Ian’s independent research project on shared rules for AI agents. People and companies may soon each have an AI that communicates, makes agreements and handles tasks for them. The project asks who may decide on a principal’s behalf, which records both sides and a third party should be able to check, and how to keep those records when a provider changes or closes. It also marks what software can check and what contracts and the law must settle. The [home page](index.html) gives a one-page introduction.

You should be able to choose your AI assistant and the custodian of your data separately. You might keep your own records or entrust them to an independent organization. [Socket ⑭](framework.html#portability) asks how you could change either provider while keeping the other.

## What did the hotel agree to?

Imagine asking your AI to contact a hotel’s AI for a work trip to San Jose. Your AI reports a prepaid rate of $280 a night with a full refund if you cancel at least 72 hours before check-in. You ask to cancel with two weeks to spare. The hotel’s AI says the booking is nonrefundable.

You have two replies and a summary that lists only the dates and price. **Can you take the original records to someone you trust for an independent check?**

[The fictional booking](questions.html#hotel) is the first of **fifteen cases from everyday life and business**, all on one page (hotel refund, coffee invitation, missing folding keyboard, five lunch boxes, airport detour, provider shutdown, stolen AI key, sudden search drop, broken phone at check-in, cited government closure orders, insolvency takeover, guardianship, death and estate, a sale between two trusts, and a meeting room booked without approval). Together they span all 18 + 1 sockets. A bilateral receipt could show which terms each side confirmed. The hotel’s reservation record could show which plan it actually booked. Either record might be missing. The replies alone cannot settle the refund.

Now imagine that a five-person firm in Hsinchu, Taiwan, runs your personal AI. The goal is for you to choose separate providers for record storage and verification. Even if the original firm closes, you should be able to share just the evidence relevant to this dispute.

## Where to start

- [Fifteen everyday cases and open questions](questions.html#cases) tells each story once and follows it with three checks: which records to ask for, and what contracts or institutions must settle. The page also has the [field notes from one two-account Muse trial](spec.html#section-8).
- [Formal definitions of the 18 + 1 sockets](framework.html#sockets) states the scope of each socket and links it to a case. ⑰ *Principal status change and governance succession* and ⑱ *Governance capacity and collective decision* are proposals awaiting validation. The [architecture](framework.html#blueprint) defines the parties and roles, treats natural persons and legal entities under one symmetric model, and separates what software can check from what requires law and institutions. The cross-cutting standard governance framework (+1) covers standard versions, open tests and verification costs.
- [Try the ranking lab](lab.html#ranking) to change what data a tool can use. The [22 essay guides](essays.html#contents) trace the research in three parts.
- [Receipt custody and timestamps](questions.html#custody) explores keeping the original privately and using a blockchain or a timestamp authority for proof of existence. A fingerprint cannot recover a lost receipt or establish the hotel’s agreement. The v0.1 verifier implements neither timestamping option.

## Evidence Verification v0.1

Read the [English web edition](spec.html) or [Traditional Chinese web edition](zh-tw/spec.html). The source texts are the [English specification](spec/ai-socket-evidence-verification-v0.1.md) and its [complete Traditional Chinese translation](spec/ai-socket-evidence-verification-v0.1.zh-TW.md).

Extracted as the first mechanically checkable slice of the architecture, the verifier evaluates responses signed with a registered credential alongside corroboration from an independent confirmation process, and flags claims that exceed the evidence available at reporting time. The program takes authenticated, normalized input as a premise and does not verify cryptographic signatures itself.

Run the [19 public test cases](spec/test-vectors-v0.1.json) offline with the [Python reference verifier](spec/verify.py):

```sh
python3 -B spec/verify.py
```

The suite also shuffles record orders, duplicates individual records, and verifies that malformed inputs fail with a nonzero exit code.

An [extended set](spec/test-vectors-v0.1-extended.json) adds 209 positive cases and 51 malformed inputs. V01–V19 stay fixed.

```sh
python3 -B spec/verify.py spec/test-vectors-v0.1-extended.json
node spec/verify.mjs spec/test-vectors-v0.1-extended.json
```

## Governance and Succession v0.2 (draft)

[English web page](spec-v02.html) · [Traditional Chinese web page](zh-tw/spec-v02.html)

[English specification](spec/ai-socket-governance-and-succession-v0.2.md) · [Traditional Chinese translation](spec/ai-socket-governance-and-succession-v0.2.zh-TW.md) · [Test vectors](spec/test-vectors-v0.2.json)

Evidence Verification v0.1 assumes that the principal still exists and that the person who signed was entitled to decide. The v0.2 draft covers situations where those assumptions fail, such as insolvency, guardianship, death, merger and a change of trustee, and decisions that need several signatures or involve a conflict of interest. It supports sockets ⑰ and ⑱, both proposals awaiting validation. The [architecture stress test](docs/architecture-stress-test.md) explains how they arose and records all 47 cases tested.

The vectors contain 122 positive cases and 72 malformed inputs that must be rejected. Two separately written verifiers each run the full set and check that record order, repeated records and unrelated fields do not change a result.

```sh
python3 -B spec/verify_v02.py
node spec/verify_v02.mjs
```

An [extended set](spec/test-vectors-v0.2-extended.json) adds 1,081 positive cases and 214 malformed inputs. The [coverage report](docs/test-vector-subtraction-analysis.md) lists what the tests protect, what they do not, and a minimal core set.

```sh
python3 -B spec/verify_v02.py spec/test-vectors-v0.2-extended.json
node spec/verify_v02.mjs spec/test-vectors-v0.2-extended.json
```

Agreement between the two programs shows that the text can be implemented consistently. It does not show that the rules are lawful or cover every situation. The draft complements v0.1, does not replace it, and is not legal advice.

## Data Custody and Portability v0.3 (draft)

[English web page](spec-v03.html) · [Traditional Chinese web page](zh-tw/spec-v03.html)

[English specification](spec/ai-socket-data-custody-and-portability-v0.3.md) · [Traditional Chinese translation](spec/ai-socket-data-custody-and-portability-v0.3.zh-TW.md) · [Test vectors](spec/test-vectors-v0.3.json)

May the custodian of a sealed receipt read it? A grant to store the receipt covers only storage. The v0.3 draft checks each request to store, read, use or present specific data against independently established current permissions. Restoring a backup cannot revive a withdrawn permission. Separate checks compare the version a custodian recovered with the last confirmed deposit and look for common control in provider disclosures. The results depend on the supplied records and cannot establish impartiality.

Both verifiers run 53 cases across six scenarios and reject 30 malformed inputs.

```sh
python3 -B spec/verify_v03.py
node spec/verify_v03.mjs
```

## Local preview

Open `index.html` or `zh-tw/index.html` directly, or run this command from the project root to reproduce the GitHub Pages subpath using only the Python 3 standard library:

```sh
python3 tools/preview.py
```

Visit [English](http://127.0.0.1:8000/ai-socket/) or [Traditional Chinese](http://127.0.0.1:8000/ai-socket/zh-tw/). Stop with Ctrl+C, or pass `--port 8080` if port 8000 is busy. The server listens only on localhost and serves an explicit file list.

| Path | Contents |
| --- | --- |
| `index.html` | One-page introduction: what AI Socket is, why it matters, what exists so far and its limits, and where each kind of reader can start |
| `assets/cases.js` | Sends old home page bookmarks (`index.html#case-01` through `#case-14`, `#case-picker` and `#records`) to the same cases in `questions.html` |
| `framework.html` | Formal definitions of parties and roles, five governance domains, 18 sockets and the cross-cutting standard governance framework (+1), six dispute tradeoffs after two rounds of AI critique, four dimensions of authority, and 48 checks |
| `spec.html` | All 11 sections of Evidence Verification v0.1, including the December 25, 2026 Muse field notes (§8) |
| `spec-v02.html` | All 12 sections of Governance and Succession v0.2 |
| `spec-v03.html` | All 9 sections of Data Custody and Portability v0.3. “Specs” opens v0.1. Each specification links to the other two |
| `lab.html`, `assets/lab.js` | Candidate filtering, inference-adoption toggle, and exhaustive 81-case ranking verification |
| `questions.html` | All fifteen cases in four groups, each with a story, three expandable checks and its sockets, plus receipt custody, timestamping, product comparisons, privacy, derived memory and inference |
| `essays.html` | Three parts and 22 essay guides (`#essay-01` through `#essay-22`) |
| `zh-tw/` | Complete Traditional Chinese editions of all eight HTML pages |
| `assets/site.css`, `assets/mark.svg`, `assets/hero.webp` | Shared responsive and print styles, mark, and editorial illustration |

Both editions share local assets and relative links with no build step, external packages, model calls, database writes, or tracking scripts. All pages remain readable with JavaScript disabled.

## Verification

```sh
python3 -B tools/check.py
```

This offline check exercises the preview server in memory across all 16 pages, verifies bidirectional language switches, links, anchors, assets, and the 18 + 1 index and structural counts, compares all three specifications in both languages word for word against their Markdown sources, checks the case groups, the structure of all fifteen cases, the redirects for old case bookmarks and that links to socket definitions use the formal names, enumerates the lab combinations independently, and runs `spec/verify.py`, `spec/verify_v02.py` and `spec/verify_v03.py` on all five vector files (1,484 valid cases and 367 malformed inputs). Run the Node.js verifiers separately with `node spec/verify.mjs`, `node spec/verify_v02.mjs` and `node spec/verify_v03.mjs`. Use the extended sets as shown above for v0.1 and v0.2. External links are checked for HTTPS and allowed domains without network requests. Update `SITE_PAGES` or `FILES` in `tools/preview.py` when adding pages or assets. Main menu items are listed in `NAV_PAGES`.

### Browser checks

1. At mobile and desktop widths, verify navigation, language switches, and headings in both editions. On the case page, jump to a case from each group and open its three checks. Open `index.html#case-11` and confirm that it lands on `questions.html#insolvency-takeover`. Switch among v0.1, v0.2 and v0.3 and open the example in §7 of v0.3. Jump from Part 2 to Guide 17 and back to contents, and confirm readability with JavaScript off.
2. In the lab, check that adding constraints narrows lists from 64 to 19 to 2 to 1 (`ABCD`). Without inference-adoption permission, both presets yield `ABC` with 0 score reads; with permission, they yield `BDC` and `BDA` with 4 reads each; equal scores yield `ABC` under different read counts.
3. Run all 81 combinations and confirm 66 changes, 15 matches, and 23 distinct top-three orders (0 vs. 324 cumulative reads).

## Publishing to GitHub Pages

In `ianTPE/ai-socket`, keep sources, documentation, and tools on `main`, and publish the static website separately from `gh-pages`.

1. Verify and commit changes on `main`. Copy the eight root HTML pages, the eight pages under `zh-tw/`, `assets/`, and `.nojekyll` to the root of `gh-pages`, review the diff, and push.
2. In **Settings → Pages → Deploy from a branch**, select `gh-pages` and `/ (root)`.
3. After deployment, test both homepages, language switches, images, and links to `questions.html#dual-trust`, `framework.html#adoption`, `essays.html#essay-22`, `lab.html#ranking`, `spec.html#section-11`, `spec-v02.html#section-12`, and `spec-v03.html#section-9` in both languages. Preserve relative paths and existing anchors.

Copyright (c) 2026 Ian (ianTPE). AI Socket Original Research. All rights reserved.
