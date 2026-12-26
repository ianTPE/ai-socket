[繁體中文說明](README.zh-TW.md) · [English website](https://iantpe.github.io/ai-socket/) · [繁體中文網站](https://iantpe.github.io/ai-socket/zh-tw/)

# AI Socket

You ask your AI to set up coffee with Alex. Alex’s AI replies, “Thursday works.” Is Alex free, did Alex agree, or did the AI accept on Alex’s behalf?

AI Socket is an independent research project about delegating work to AI while keeping control over decisions. It asks what an agent may do, what it may reveal, and what evidence supports its report to you.

## Where to start

- **Try it.** [Set up coffee](learn.html#lesson-1) and see what reaches Alex’s AI. Change two instructions and compare the results.
- **Explore the ideas.** Pick a story from [22 essay guides](essays.html#contents) or [rank four photography classes](lab.html#ranking). Can identical rankings hide different uses of your data?
- **Review the research.** Use [nine everyday scenarios](questions.html#cases) to test the [architecture](framework.html#blueprint). Its 13 sockets locate responsibilities. The 48 proposed checks remain research hypotheses.

[Socket ⑪](framework.html#loyalty) explores loyalty and the ability to switch agents. In the [airport scenario](questions.html#loyalty-test), two travelers have different priorities. When should their agents warn them, suggest a new route or actually change it?

## Nine lessons

The exercises use fictional people, messages, times, orders and outcomes. Lessons 1–4 also identify observations from a coffee invitation using two Muse accounts on December 25, 2026. We tried each situation once. We relied on public documentation for the other products. The exercises do not assume these services work together.

| Lesson | Try this |
| --- | --- |
| [1. Send a message](learn.html#lesson-1) | Predict what happens, then select **Hand to AI**. Change the preview and disclosure switches separately. |
| [2. Stop a message](learn.html#lesson-2) | Distinguish stopping a queued message, canceling one invitation and ending a connection. |
| [3. Protect a private detail](learn.html#lesson-3) | Swap roles. Decide what Alex needs to know about your interview. |
| [4. Identify who agreed](learn.html#lesson-4) | Compare availability, personal agreement and acceptance under a standing rule. |
| [5. Find the missing time](learn.html#lesson-5) | Try three ways of using a preference. Which two give Alex the same options? |
| [6. Check the guest list](learn.html#lesson-6) | Compare email recipients with calendar invitees. |
| [7. Check the terms](learn.html#lesson-7) | Work out which version of a cancellation policy applied when you booked. |
| [8. Follow the refund](learn.html#lesson-8) | Check what remains to be done after cancellation. |
| [9. Change assistants](learn.html#lesson-9) | Read the instructions carried over from Lesson 1. Decide which details a new assistant may keep. |

The lessons link to [Muse Network](https://about.fb.com/news/2026/12/muse-network-connect-your-muses-and-get-more-done-together/), [Muse sharing rules](https://muse.ai/blog/how-we-built-muse-network), [Calendar replies](https://support.google.com/calendar/answer/37135?hl=en), [Gemini in Gmail](https://support.google.com/mail/answer/16865189?hl=en) and [paid appointments](https://support.google.com/calendar/answer/13762729?hl=en).

Share a link such as `learn.html#lesson-5`. Switching languages keeps the lesson number. Choices stay on the current page and are not part of the URL. Lesson 9 uses the defaults if you skip Lesson 1. Printing expands all nine lessons and includes teaching prompts. Use A4 portrait with browser headers and footers off.

## Evidence Verification v0.1

Read the [English web edition](spec.html) or [Traditional Chinese web edition](zh-tw/spec.html). The source texts are the [English specification](spec/ai-socket-evidence-verification-v0.1.md) and its [complete Traditional Chinese translation](spec/ai-socket-evidence-verification-v0.1.zh-TW.md).

The verifier checks the response signed with a registered credential and whether an independent process corroborates it. It flags claims that go beyond the evidence available at reporting time. For example, when the credential approves but the independent process records a refusal, neither independent approval nor independent refusal is established. The program takes authenticated, normalized input as a premise. It does not verify signatures itself.

Run the [19 public test cases](spec/test-vectors-v0.1.json) offline with the [Python reference verifier](spec/verify.py).

```sh
python3 -B spec/verify.py
```

The suite also shuffles each list, duplicates records individually and checks that malformed input is rejected. A failure produces a nonzero exit code.

## Local preview

Open `index.html` or `zh-tw/index.html` directly, or run this command from the project root to reproduce the GitHub Pages subpath.

```sh
python3 tools/preview.py
```

Visit [English](http://127.0.0.1:8000/ai-socket/) or [繁體中文](http://127.0.0.1:8000/ai-socket/zh-tw/). Stop with Ctrl+C. If the port is busy, run `python3 tools/preview.py --port 8080` and use the printed address. The server listens only on localhost and serves an explicit file list.

| Path | Contents |
| --- | --- |
| `index.html` | Three starting points, lesson index and expandable research notes |
| `learn.html`, `assets/learn.js` | Nine lessons, message previews, suggested times, recap and printing |
| `essays.html` | Three parts and 22 guides, from `#essay-01` through `#essay-22` |
| `lab.html`, `assets/lab.js` | List filtering, permission controls and exhaustive ranking experiment |
| `framework.html` | Architecture, 13 sockets, four dimensions of authority, 48 proposed checks and limits |
| `questions.html` | Seven sections on design gaps, privacy, memory, inference and further research |
| `spec.html` | All 11 sections of the v0.1 specification |
| `zh-tw/` | Traditional Chinese editions of all seven HTML pages |
| `assets/site.css`, `assets/mark.svg`, `assets/hero.webp` | Shared responsive and print styles, logo and illustration |

Both languages share the same local assets and use relative links. No build step, third-party packages or tracking scripts are required. Lessons and experiments send no messages, call no models and save no answers to a database. Examples, essays and experiment results remain readable without JavaScript.

## Verification

```sh
python3 -B tools/check.py
```

This offline check uses Python 3 and the standard library. It exercises the preview server in memory, checks all 14 pages, language switches, links, anchors, assets and content counts, and compares the specification sections with the Markdown sources. It also enumerates the lab results independently and runs the evidence suite. External references are checked for HTTPS and allowed domains without fetching them. Update `SITE_PAGES` or `FILES` in `tools/preview.py` when adding pages or assets.

### Browser checks

1. At mobile and desktop widths, check navigation and headings in both languages. Jump from part two to Guide 17 and back to the contents. Check readability with JavaScript off.
2. In Lesson 1, select **Hand to AI** to reveal the conversation, two switches and the Muse observation. Previewing keeps the message on your side. The other switch adds the interview. Check the Lesson 9 recap, then use **Start over** to reset both switches.
3. Open Lesson 5 directly and switch languages. Test all three choices, previous and next links and browser history. Alex can take the afternoon slot unless it was filtered out.
4. In the lab, check that adding constraints reduces the list count from 64 to 19 to 2 to 1, leaving ABCD.
5. Without permission, both presets give ABC and zero score reads. With permission, they give BDC and BDA with four reads each. Equal scores give ABC either way.
6. Run all 81 combinations. Expect 66 changes, 15 matches and 23 distinct orders, with zero reads without permission and 324 with permission.

## Publishing to GitHub Pages

In `ianTPE/ai-socket`, keep sources, documentation and tools on `main`. Publish the static website separately from `gh-pages`. Local preview and verification require no GitHub account.

1. Verify and commit the reviewed source changes on `main`. Copy the seven root HTML pages, the seven pages under `zh-tw/`, the shared `assets/` directory and `.nojekyll` to the root of `gh-pages`, preserving paths. Review the diff before committing and pushing that branch.
2. For initial setup, choose **Settings → Pages → Deploy from a branch**, select `gh-pages` and `/ (root)`, and save.
3. After deployment, test both homepages, language switches, images and links to `learn.html#lesson-1`, `essays.html#essay-22`, `lab.html#ranking` and `spec.html#section-11` in each language. Preserve relative paths and existing anchors so previously shared links keep working.

Copyright (c) 2026 Ian (ianTPE). AI Socket Original Research. All rights reserved.
