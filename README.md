[繁體中文說明](README.zh-TW.md) · [English website](https://iantpe.github.io/ai-socket/) · [繁體中文網站](https://iantpe.github.io/ai-socket/zh-tw/)

# AI Socket

[Architecture](https://iantpe.github.io/ai-socket/framework.html) · [Evidence Spec v0.1](https://iantpe.github.io/ai-socket/spec.html) · [Interactive Lab](https://iantpe.github.io/ai-socket/lab.html) · [Open Questions](https://iantpe.github.io/ai-socket/questions.html) · [Essay Guides](https://iantpe.github.io/ai-socket/essays.html)

Your AI places an order and the money is already gone. The platform says the deal is binding, your AI vendor says it is not responsible, and every log and rule sits on someone else’s server. Can you stop it at once, prove what happened, contain your loss without a three-year lawsuit, and unplug to switch AI providers?

Electricity reached every household and small workshop not through power plants alone, but through circuit breakers, meters, vendor-neutral sockets, and legally enforced liability. Commercial markets will keep advancing AI capability on their own; **AI Socket is an independent research project and draft specification (not a live claims-recovery service)** working back from 30-year universal adoption to separate what open protocols can check from what public law must enforce across five missing foundations:

- **Circuit breakers and candidate logs**: Bound authority, trim data, stop actions midstream, and log candidate sources against silent filtering.
- **Cross-venue verifiable receipts**: Share one salted receipt across courts, regulators, police, and redacted public self-defense without mass surveillance.
- **Fair rules between big and small firms**: Connect via open self-tests, lock review and ranking rule versions, and curb coercive data demands.
- **Switching AI providers without lock-in**: Keep endpoints and receipt vaults independent so you can exit even if an outgoing vendor fails or turns hostile.
- **Fast loss containment and public fallbacks**: Interface with credential freezes, first-loss compensation, third-party redress, human help, and neutral governance.

## Where to start

- **Map the 16 sockets and two-half split.** Open the [Architecture](framework.html#blueprint) to see the two-bank bridge, [all 16 boundary sockets plus the cross-cutting governance frame](framework.html#sockets), and the [six explicit tradeoffs from two rounds of AI critique](framework.html#adoption).
- **Check the executable evidence rules.** Read [Evidence Verification v0.1](spec.html) to see how software separates credential approvals, independent confirmations, and agent overclaims.
- **Test inference boundaries and open questions.** Without signing into any commercial product, use the [ranking lab](lab.html#ranking), [22 essay guides](essays.html#contents), and [Open Questions](questions.html#cases) (alongside the December 25, 2026 two-account Muse field notes in [Spec v0.1 §8](spec.html#section-8)) to inspect where delegation boundaries, silent option filtering, policy changes, refunds, and provider handoffs break down.

## Evidence Verification v0.1

Read the [English web edition](spec.html) or [Traditional Chinese web edition](zh-tw/spec.html). The source texts are the [English specification](spec/ai-socket-evidence-verification-v0.1.md) and its [complete Traditional Chinese translation](spec/ai-socket-evidence-verification-v0.1.zh-TW.md).

Extracted as the first mechanically checkable slice of the architecture, the verifier evaluates responses signed with a registered credential alongside corroboration from an independent confirmation process, and flags claims that exceed the evidence available at reporting time. The program takes authenticated, normalized input as a premise and does not verify cryptographic signatures itself.

Run the [19 public test cases](spec/test-vectors-v0.1.json) offline with the [Python reference verifier](spec/verify.py):

```sh
python3 -B spec/verify.py
```

The suite also shuffles record orders, duplicates individual records, and verifies that malformed inputs fail with a nonzero exit code.

## Local preview

Open `index.html` or `zh-tw/index.html` directly, or run this command from the project root to reproduce the GitHub Pages subpath using only the Python 3 standard library:

```sh
python3 tools/preview.py
```

Visit [English](http://127.0.0.1:8000/ai-socket/) or [繁體中文](http://127.0.0.1:8000/ai-socket/zh-tw/). Stop with Ctrl+C, or pass `--port 8080` if port 8000 is busy. The server listens only on localhost and serves an explicit file list.

| Path | Contents |
| --- | --- |
| `index.html` | Dispute-scene opening, three routes, and expandable 16-socket blueprint notes |
| `framework.html` | Full two-bank blueprint (16 boundary sockets + cross-cutting governance frame), two rounds of AI critique and six explicit tradeoffs, four dimensions of authority, and 48 checks |
| `spec.html` | All 11 sections of Evidence Verification v0.1, including the December 25, 2026 Muse field notes (§8) |
| `lab.html`, `assets/lab.js` | Candidate filtering, inference-adoption toggle, and exhaustive 81-case ranking verification |
| `questions.html` | Product and field-test comparisons, privacy, derived memory, reverse-inference risks, and loyalty tests |
| `essays.html` | Three parts and 22 essay guides (`#essay-01` through `#essay-22`) |
| `zh-tw/` | Complete Traditional Chinese editions of all six HTML pages |
| `assets/site.css`, `assets/mark.svg`, `assets/hero.webp` | Shared responsive and print styles, mark, and editorial illustration |

Both editions share local assets and relative links with no build step, external packages, model calls, database writes, or tracking scripts. All pages remain readable with JavaScript disabled.

## Verification

```sh
python3 -B tools/check.py
```

This offline check exercises the preview server in memory across all 12 pages, verifies bidirectional language switches, links, anchors, assets, and structural counts, compares `spec.html` and `zh-tw/spec.html` against their Markdown sources, enumerates the lab combinations independently, and runs `spec/verify.py`. External links are checked for HTTPS and allowed domains without network requests. Update `SITE_PAGES` or `FILES` in `tools/preview.py` when adding pages or assets.

### Browser checks

1. At mobile and desktop widths, verify navigation, language switches, and headings in both editions. Jump from Part 2 to Guide 17 and back to contents, and confirm readability with JavaScript off.
2. In the lab, check that adding constraints narrows lists from 64 to 19 to 2 to 1 (`ABCD`). Without inference-adoption permission, both presets yield `ABC` with 0 score reads; with permission, they yield `BDC` and `BDA` with 4 reads each; equal scores yield `ABC` under different read counts.
3. Run all 81 combinations and confirm 66 changes, 15 matches, and 23 distinct top-three orders (0 vs. 324 cumulative reads).

## Publishing to GitHub Pages

In `ianTPE/ai-socket`, keep sources, documentation, and tools on `main`, and publish the static website separately from `gh-pages`.

1. Verify and commit changes on `main`. Copy the six root HTML pages, the six pages under `zh-tw/`, `assets/`, and `.nojekyll` to the root of `gh-pages`, review the diff, and push.
2. In **Settings → Pages → Deploy from a branch**, select `gh-pages` and `/ (root)`.
3. After deployment, test both homepages, language switches, images, and links to `framework.html#adoption`, `essays.html#essay-22`, `lab.html#ranking`, and `spec.html#section-11` in both languages. Preserve relative paths and existing anchors.

Copyright (c) 2026 Ian (ianTPE). AI Socket Original Research. All rights reserved.
