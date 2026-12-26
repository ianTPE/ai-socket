[繁體中文說明](README.zh-TW.md) · [English website](https://iantpe.github.io/ai-socket/) · [繁體中文網站](https://iantpe.github.io/ai-socket/zh-tw/)

# AI Socket

[Architecture](https://iantpe.github.io/ai-socket/framework.html) · [Evidence Spec v0.1](https://iantpe.github.io/ai-socket/spec.html) · [Nine Minimal Scenarios](https://iantpe.github.io/ai-socket/learn.html) · [Essay Guides](https://iantpe.github.io/ai-socket/essays.html) · [Interactive Lab](https://iantpe.github.io/ai-socket/lab.html)

Your AI places an order and the money is already gone. The platform says the deal is binding, your AI vendor says it is not responsible, and every log and rule sits on someone else’s server. Can you stop it at once, prove what happened, contain your loss without a three-year lawsuit, and unplug to switch AI providers?

Electricity reached every household and small workshop not through power plants alone, but through circuit breakers, meters, vendor-neutral sockets, and legally enforced liability. Commercial markets will keep advancing AI capability on their own; **AI Socket is an independent research project and draft specification (not a live claims-recovery service)** working back from 30-year universal adoption to separate what open protocols can check from what public law must enforce across five missing foundations:

- **Circuit breakers and candidate logs**: Bound authority, trim data, stop actions midstream, and log candidate sources against silent filtering.
- **Cross-venue verifiable receipts**: Share one salted receipt across courts, regulators, police, and redacted public self-defense without mass surveillance.
- **Fair rules between big and small firms**: Connect via open self-tests, lock review and ranking rule versions, and curb coercive data demands.
- **Switching AI providers without lock-in**: Keep endpoints and receipt vaults independent so you can exit even if an outgoing vendor fails or turns hostile.
- **Fast loss containment and public fallbacks**: Interface with credential freezes, first-loss compensation, third-party redress, human help, and neutral governance.

## Where to start

- **Map the 16 sockets and two-half split.** Open the [Architecture](framework.html#blueprint) to see the two-bank bridge, [all 16 boundary sockets plus the cross-cutting governance frame](framework.html#sockets), and the [six explicit tradeoffs from our two-round five-AI debate](framework.html#adoption).
- **Check the executable evidence rules.** Read [Evidence Verification v0.1](spec.html) to see how software separates credential approvals, independent confirmations, and agent overclaims.
- **Test failure modes in minimal scenarios.** Without signing into any commercial product, use the [nine minimal lessons](learn.html), [22 essay guides](essays.html#contents), and the [ranking lab](lab.html#ranking) as a microscope to watch where delegation boundaries, policy changes, refunds, hidden ranking inferences, and provider handoffs break down—then review remaining gaps in [Open Questions](questions.html#cases).

## Evidence Verification v0.1

Read the [English web edition](spec.html) or [Traditional Chinese web edition](zh-tw/spec.html). The source texts are the [English specification](spec/ai-socket-evidence-verification-v0.1.md) and its [complete Traditional Chinese translation](spec/ai-socket-evidence-verification-v0.1.zh-TW.md).

Extracted as the first mechanically checkable slice of the architecture, the verifier evaluates responses signed with a registered credential alongside corroboration from an independent confirmation process, and flags claims that exceed the evidence available at reporting time. The program takes authenticated, normalized input as a premise and does not verify cryptographic signatures itself.

Run the [19 public test cases](spec/test-vectors-v0.1.json) offline with the [Python reference verifier](spec/verify.py):

```sh
python3 -B spec/verify.py
```

The suite also shuffles record orders, duplicates individual records, and verifies that malformed inputs fail with a nonzero exit code.

## Nine minimal scenarios (a zero-login microscope)

High-stakes commercial disputes and cross-institution failures usually begin with the same elementary fractures: who had permission to speak externally, whether a reply meant availability or a binding commitment, which version of a rule governed at the moment of action, and what breaks when switching AI providers mid-transaction. The nine lessons use everyday scheduling and paid bookings as minimal unit tests with fictional data. Lessons 1–4 also note observations from a single trial between two Muse accounts on December 25, 2026; other products are referenced from public documentation without sign-in or assumed interoperability.

| Lesson | Boundary under test |
| --- | --- |
| [1. Send a message](learn.html#lesson-1) | Work vs. disclosure authority before an agent contacts another party (Sockets ③, ⑤). |
| [2. Stop a message](learn.html#lesson-2) | Stopping a queued message, canceling one commitment, and revoking a channel (Socket ⑧). |
| [3. Protect a private detail](learn.html#lesson-3) | Trimming unnecessary personal or business context at the boundary (Socket ⑤). |
| [4. Identify who agreed](learn.html#lesson-4) | Separating free slots, personal agreement, and standing-rule acceptance in receipts (Sockets ①, ②, ⑥, ⑫). |
| [5. Find the missing time](learn.html#lesson-5) | How inferred preferences silently filter candidate options before the other side sees them (Socket ⑮). |
| [6. Check the guest list](learn.html#lesson-6) | Reconciling message recipients against actual resource changes (Socket ⑫). |
| [7. Check the terms](learn.html#lesson-7) | Checking the institutional policy or public-law version in force when a commitment was made (Sockets ⑦, ⑯). |
| [8. Follow the refund](learn.html#lesson-8) | Separating cancellation from settlement and human escalation when fulfillment stalls (Sockets ⑨, ⑩, ⑬). |
| [9. Change assistants](learn.html#lesson-9) | Handing off standing rules and open tasks to a new AI provider without leaking private history (Socket ⑭). |

The lessons cite [Muse Network](https://about.fb.com/news/2026/12/muse-network-connect-your-muses-and-get-more-done-together/), [Muse sharing rules](https://muse.ai/blog/how-we-built-muse-network), [Calendar replies](https://support.google.com/calendar/answer/37135?hl=en), [Gemini in Gmail](https://support.google.com/mail/answer/16865189?hl=en), and [paid appointments](https://support.google.com/calendar/answer/13762729?hl=en). Share links such as `learn.html#lesson-5`; switching languages preserves the lesson number, choices stay local to the page, and printing expands all nine lessons in A4 portrait.

## Local preview

Open `index.html` or `zh-tw/index.html` directly, or run this command from the project root to reproduce the GitHub Pages subpath using only the Python 3 standard library:

```sh
python3 tools/preview.py
```

Visit [English](http://127.0.0.1:8000/ai-socket/) or [繁體中文](http://127.0.0.1:8000/ai-socket/zh-tw/). Stop with Ctrl+C, or pass `--port 8080` if port 8000 is busy. The server listens only on localhost and serves an explicit file list.

| Path | Contents |
| --- | --- |
| `index.html` | Dispute-scene opening, three routes, nine-lesson microscope index, and 16-socket blueprint notes |
| `framework.html` | Full two-bank blueprint (16 boundary sockets + cross-cutting governance frame), two-round five-AI debate and six explicit tradeoffs, four dimensions of authority, and 48 checks |
| `spec.html` | All 11 sections of Evidence Verification v0.1 |
| `learn.html`, `assets/learn.js` | Nine minimal interactive scenarios, previews, provider-switch recap, and print view |
| `essays.html` | Three parts and 22 essay guides (`#essay-01` through `#essay-22`) |
| `lab.html`, `assets/lab.js` | Candidate filtering, inference-adoption toggle, and exhaustive 81-case ranking verification |
| `questions.html` | Design gaps, privacy, derived memory, reverse-inference risks, and loyalty tests |
| `zh-tw/` | Complete Traditional Chinese editions of all seven HTML pages |
| `assets/site.css`, `assets/mark.svg`, `assets/hero.webp` | Shared responsive and print styles, mark, and editorial illustration |

Both editions share local assets and relative links with no build step, external packages, model calls, database writes, or tracking scripts. All pages remain readable with JavaScript disabled.

## Verification

```sh
python3 -B tools/check.py
```

This offline check exercises the preview server in memory across all 14 pages, verifies bidirectional language switches, links, anchors, assets, and structural counts, compares `spec.html` and `zh-tw/spec.html` against their Markdown sources, enumerates the lab combinations independently, and runs `spec/verify.py`. External links are checked for HTTPS and allowed domains without network requests. Update `SITE_PAGES` or `FILES` in `tools/preview.py` when adding pages or assets.

### Browser checks

1. At mobile and desktop widths, verify navigation, language switches, and headings in both editions. Jump from Part 2 to Guide 17 and back to contents, and confirm readability with JavaScript off.
2. In Lesson 1, select **Hand to AI** to reveal the exchange, two switches, and the Muse field note. Toggle preview and disclosure separately, verify the Lesson 9 handoff recap updates, and use **Start over** to reset.
3. Open Lesson 5 directly, switch languages, and compare how all three preference modes affect candidate options and reminders.
4. In the lab, check that adding constraints narrows lists from 64 to 19 to 2 to 1 (`ABCD`). Without inference-adoption permission, both presets yield `ABC` with 0 score reads; with permission, they yield `BDC` and `BDA` with 4 reads each; equal scores yield `ABC` under different read counts.
5. Run all 81 combinations and confirm 66 changes, 15 matches, and 23 distinct top-three orders (0 vs. 324 cumulative reads).

## Publishing to GitHub Pages

In `ianTPE/ai-socket`, keep sources, documentation, and tools on `main`, and publish the static website separately from `gh-pages`.

1. Verify and commit changes on `main`. Copy the seven root HTML pages, the seven pages under `zh-tw/`, `assets/`, and `.nojekyll` to the root of `gh-pages`, review the diff, and push.
2. In **Settings → Pages → Deploy from a branch**, select `gh-pages` and `/ (root)`.
3. After deployment, test both homepages, language switches, images, and links to `framework.html#adoption`, `learn.html#lesson-1`, `essays.html#essay-22`, `lab.html#ranking`, and `spec.html#section-11` in both languages. Preserve relative paths and existing anchors.

Copyright (c) 2026 Ian (ianTPE). AI Socket Original Research. All rights reserved.
