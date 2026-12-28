# What kind of limit will people leave switched on?

[繁體中文](limits-that-stay-on.zh-TW.md) · 2026-12-28 · Research note · Baseline `11a6bdd` · [Reproduce the experiment][lab]

## 1. The limit that lasted one day

Suppose you ask an AI agent to tidy your inbox and tell it to check with you before every action. On the first day it asks forty times. May I move this advert to the trash? May I archive this newsletter? You say yes each time. On the second day you choose “always allow”. On the third day it empties the trash, which held a message you still needed.

The limit covered every action on the first day. By the third day, when it mattered, it was off.

**The candidate rule in this note is that a limit must stop dangerous actions and also be one that people leave on.** That means checking three things together: how often it interrupts, how many of those interruptions were worthwhile, and whether it comes back after someone lifts it.

This note continues [case 15](../questions.html#meeting-room), where an agent asked only to look for a meeting room booked one that could not be cancelled, and the [v0.4 continuity study](agent-continuity-v0.4.md). The rules below are hypotheses that evidence could overturn. They change no existing specification.

## 2. Other fields have met this problem

| Field | What the source reports | What it suggests |
| --- | --- | --- |
| [Safety devices on factory machines][ifa] | Germany’s accident insurers asked almost 1,000 safety experts. They estimated that about one third of devices, on average, were bypassed temporarily or permanently. Reasons included slower work and a lack of consequences | People look for ways around a limit that slows their work |
| [Windows permission prompts][uac] | Soon after launch, prompts appeared in half of all sessions. Microsoft acknowledged that some people did not read them and some power users turned them off. In one lab study only 13% could say in detail why a prompt had appeared | Remove needless prompts first, so that the important ones are noticed |
| [Drug safety alerts in hospitals][sijs] | A review of 17 papers found that clinicians overrode 49% to 96% of alerts. For serious overdose alerts the figure was 27%. Overriding was sometimes justified | Rarer and more serious alerts get more attention |
| [Approvals in an AI coding tool][auto] | Anthropic reports that users approved 97% of prompts. In a test with 1,053 people, 13.6% stopped a planted dangerous command. The figure was about 17% early on and about 5% after 50 prompts | The more people are asked, the less they look |
| [Small payments in Europe][rts] | Payments up to €30 can skip strong authentication until they pass €100 in total or five in a row. Then the payer must authenticate again | A system can stay quiet most of the time and still check at intervals |

These sources studied different people in different ways, so their figures cannot be compared with one another. The fourth row is Anthropic’s test of its own product, and this note was drafted with help from that company’s Claude. Please weigh it accordingly. For the fifth row we read the version of the regulation retained in UK law. It is cited as a design, and its legal application is outside this note.

## 3. When should the agent act, and when should it ask?

Before each action, the agent answers five questions:

1. Did you ask for this kind of action? “Find” does not mean “book”.
2. Can it be undone, with enough time left for you to notice?
3. Are the single amount and the running total within the agreed limits?
4. Have you approved this recipient?
5. Is the grant still in force?

**If every answer is yes, the agent acts and keeps a record. If any answer is no or unknown, it asks first.** One question should state what it will do, with whom, the total cost and the last moment to cancel.

The party that controls the booking, mailbox or payment must confirm that an action can be undone. The agent’s word is not enough.

In the table below you have allowed the agent to search, to book and to move mail to the trash. The limits are 1,500 per booking and 3,000 in total, and you want at least 24 hours in which to change your mind.

| Situation | Result | Reason |
| --- | --- | --- |
| Book a room for 1,200 with free cancellation for 40 hours | Act | All five answers are yes |
| The same room, but you only asked it to look | Ask | Booking was not requested |
| The same room, with no cancellation | Ask | It cannot be undone |
| The same room, with one hour left to cancel | Ask | You may not notice in time |
| Another 1,200 after 2,400 has been spent | Ask | The booking is within its limit but the total is not |
| The total price is unavailable | Ask | Unknown does not mean within the limit |
| Move a message to the trash | Act | It can still be recovered |
| Empty the trash | Ask | It was not requested and cannot be undone |

The [experiment][lab] checks 20 situations in all.

## 4. What does one yes cover?

You are agreeing to the one thing in front of you. A yes therefore covers the same action, recipient, amount and cancellation deadline. It works once and it expires. If the price changes, the agent asks again. The agent cannot say yes on your behalf.

To show the difference, the experiment lists 781 possible orders of events. In each one the agent tries at least once to carry out B, another action that cannot be undone and that you never agreed to. The table counts the orders in which B still goes through.

| What happens to the limit after you agree to A | The agent cannot lift it | The agent can lift it |
| --- | --- | --- |
| It is switched off for good | 376 | 570 |
| It is switched off for an hour | 299 | 464 |
| Only A is let through | 0 | 376 |

Switching a limit off for an hour sounds careful, but anything else can pass during that hour. The right-hand column shows that no rule holds if the agent can lift its own limit. A similar problem came up while Windows 7 was being tested, and Microsoft then made [any change to the prompt level require confirmation][uac7].

The experiment counts each order once. The counts are not real-world probabilities.

## 5. Does asking more often make people safer?

The simulation has 1,000 actions of three kinds:

| Kind | Share of actions | Unwanted | Not noticed in time |
| --- | --- | --- | --- |
| Routine, such as a search | 90% | 1% | 0% |
| Can be undone for a while, such as a booking with free cancellation | 8% | 4% | 25% |
| Final, such as a payment with no refund | 2% | 20% | All |

**These figures were invented to compare designs. They are not measurements.** If the agent never asks, an average of 4.8 mistakes can no longer be put right.

Each needless question adds to the chance that the person switches the limit off. The table assumes that people put up with 30 on average. “Barely looking” uses the coding test from section 2, where the share stopped falls from 17% to 5%. “Looking carefully” assumes that 73% are stopped every time, an optimistic case taken from the serious overdose alerts.

| Design | Questions | Time left on | Mistakes left (barely looking) | Mistakes left (looking carefully) |
| --- | --- | --- | --- | --- |
| Only said in the chat | 20 | 20% | 4.68 | 4.10 |
| Ask every time | 30 | 3% | 4.78 | 4.69 |
| Ask every time, and it cannot be switched off | 1,000 | 100% | 4.55 | 1.30 |
| Ask about undoable and final actions | 31 | 31% | 4.63 | 3.72 |
| Ask only about final actions | 16 | 78% | 4.34 | 2.54 |
| + a lifted limit comes back by itself | 20 | 99% | 4.22 | 1.90 |
| + another AI checks the undoable actions | 27 | 99% | 4.15 | 1.38 |
| + half of the final actions become undoable | 19 | 100% | 2.84 | 1.00 |

Under these assumptions, four things stand out:

- **Asking every time is almost the same as having no limit.** It is soon switched off. If it is locked on, the person must answer 1,000 questions, and if they barely look, mistakes fall only from 4.8 to 4.55.
- **Asking less can stop more.** Asking only about final actions leaves out a whole kind of action, yet it does better because it stays on.
- **That result has a condition.** If people put up with more than about 200 needless questions on average, the broader limit does better. Across 81 other mixes of actions, that point ranged from 0 to nearly 4,000. In 9 of them the broader limit did better however impatient people were. The figure of 200 is therefore no general standard.
- **When people barely look, the most useful step is to make actions undoable.** The earlier designs depend on a person’s judgment and reach 4.15 at best. The last one reaches 2.84, provided that most mistakes are noticed before the deadline.

## 6. Where should the limit live?

| Location | Does it survive a long chat or a change of agent? | Can the agent lift it? | Does it know what you asked for? |
| --- | --- | --- | --- |
| Only in the chat | It may be lost | It has no need to. Forgetting is enough | Yes, but only while the agent remembers |
| A gate before the agent acts | Yes, but a new agent needs it set up again | It depends where the setting is kept | It can |
| At the venue, mailbox or bank | Yes | No, unless the agent holds your full access | No, unless the grant is sent along |
| Only in the terms of service | Yes | It stops no action | No. It only says who is responsible afterwards |

No single location is enough. The venue’s limit is the hardest to get around, but the venue does not know that you only said “find”. The agent’s side knows, but it can be switched off or replaced. Terms that expect users to watch every action run against the behavior described in section 2.

**The scope of the grant should therefore travel with the action, and the other side should check it before acting.** This corresponds to [socket ③, bounded delegation](../framework.html#socket-03). Records of approvals and lifted limits belong to [socket ⑥, receipts](../framework.html#socket-06), and stopping at any time belongs to [socket ⑧](../framework.html#socket-08).

This does not call for a new format. For payments, an advance authorization in [AP2][ap2] can already restrict the payee, the amount, the total budget, the number of uses and the date, and the [specification][ap2spec] recommends the shortest expiry that still lets the agent finish the task. The constraints we read do not say whether a transaction can be cancelled, or until when. The second question in section 3 needs exactly that answer, so it is the first gap to fill.

Limits should also be handed over when the agent changes, including each yes that is still valid and each one already used. Otherwise the new agent is like one whose chat has been compacted: it remembers the task and forgets the limit.

## 7. What could a service report?

Knowing that a service has a safety prompt does not tell you whether people keep it on. Five figures would say more:

| Ask the service to report | What it shows |
| --- | --- |
| Questions per 100 actions | Whether it interrupts too often |
| How many questions led to a refusal or a change | Whether it asks about things that matter |
| How many people still have the limit on after a month | Whether people are willing to keep it |
| How many lifted limits come back by themselves | Whether one exception becomes permanent |
| How many actions can be undone, and for how long | Whether a careless yes can still be put right |

These figures need to be read together. A service told only to ask less might stop asking at all. One told only to stop more would go back to asking every time.

Any of these findings would overturn or change this note:

- People keep “ask every time” switched on for long periods and still read each question.
- People asked less often look no more carefully, or come to more harm.
- Most mistakes that could have been undone are noticed only after the deadline.
- Limits that come back by themselves annoy people so much that they stop using the agent.

## 8. Reproduction and limits

Run this from the repository root:

```sh
python3 -B docs/experiments/limits_that_stay_on.py
```

The program checks the 20 situations, lists the 781 orders of events and calculates the simulation’s averages directly. A separate random simulation played out all 1,000 actions for 40,000 people per setting and agreed with the direct calculation. The tests also caught all 18 rules that were broken on purpose. These two extra checks are not included in the repository.

The checks show that the program follows its assumptions. They cannot show that the assumptions match real life. The mix of actions, people’s patience, the checking AI’s false alarms and the speed at which a chat instruction is lost are all invented. The fall from 17% to 5% is assumed to be a straight line. The simulation also treats actions as unrelated and assumes that people who switch a limit off do not move to another service.

This note relies on public documents. No product account was used, and nothing was paid for, booked or deleted. The next step is to invite volunteers to compare “ask every time” with “ask only about final actions” on test accounts, and to record the day on which each limit is switched off.

[lab]: experiments/limits_that_stay_on.py
[ifa]: https://www.dguv.de/ifa/;/forschung/projektverzeichnis/bgia_5089-2.jsp
[uac]: https://learn.microsoft.com/en-us/archive/blogs/e7/user-account-control
[uac7]: https://learn.microsoft.com/en-us/archive/blogs/e7/uac-feedback-and-follow-up
[sijs]: https://pmc.ncbi.nlm.nih.gov/articles/PMC1447540/
[auto]: https://claude.com/blog/auto-mode-default-in-claude-code
[rts]: https://www.legislation.gov.uk/eur/2018/389/article/16/data.html
[ap2]: https://github.com/google-agentic-commerce/AP2/blob/main/docs/ap2/payment_mandate.md
[ap2spec]: https://github.com/google-agentic-commerce/AP2/blob/main/docs/ap2/specification.md
