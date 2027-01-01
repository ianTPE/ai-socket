# Test vector coverage and opportunities for simplification

**Primary text** English · [Traditional Chinese (繁體中文)](test-vector-subtraction-analysis.zh-TW.md)

**Author** Ian Chou (ianTPE) · **Research report · 2026-12-27 · First edition, not yet reviewed by legal professionals**

Copyright (c) 2026 Ian Chou (ianTPE). AI Socket Original Research. Licensed under CC BY-NC-ND 4.0.

**Purpose** We expanded the test suite to more than 1,000 cases, then used it to assess what we could remove from the specifications, socket descriptions and website. This report lists candidates for removal. We have made no cuts.<br>
**Scope** [AI Socket Evidence Verification v0.1](../spec/ai-socket-evidence-verification-v0.1.md), [AI Socket Governance and Succession v0.2](../spec/ai-socket-governance-and-succession-v0.2.md), the [architecture page](../framework.html), the [home page](../index.html) and the [cases page](../questions.html).

## 0. Conclusions

1. **The suite covers every item we measured.** The four test files contain 1,431 valid cases and 337 malformed inputs. At least one test exercises each result category, detects each of the 161 manually specified rule changes and covers each of the 215 rejection conditions in v0.2.
2. **The original baseline had significant gaps.** With only the original 141 cases, 44 of the 161 rule changes would have gone undetected.
3. **A small core suffices.** Just 21 cases for v0.1 and 82 for v0.2, or **103 cases** in all, detect the same set of rule errors. Malformed inputs count separately (see §2.4).
4. **The specifications have no unreachable branches, but some fields can be combined.** The contents of 7 fields have no effect on the results. We found 6 other opportunities to consolidate or simplify the specifications.
5. **Two questions need answers before we make any cuts.** The more serious one concerns conflicting takeover documents. A credential whose authority had ended regains some powers, including access to private records (see §4.1).
6. **The suite does not cover the wording of socket definitions or the stories on the website.** The 1,431 cases test only the evaluation rules in the two specifications. Even if every test passes after we shorten a definition or a story, we still need to check whether the edit was sound.

## 1. Methods and limitations

### 1.1 How we derived the expected results

We derived the expected results independently of the verifiers.

- **v0.1** We wrote a 16-row decision table by hand from §§6–7 and expanded it into cases.
- **v0.2 succession cases** We first drew up a table showing who held which powers during each interval. We worked backward from that table to construct the events and read the answers directly from the intervals. The verifier works in the opposite direction, replaying the events one at a time.
- **Other v0.2 cases** We wrote the expected results by hand or derived them by simple counting.

Only after fixing the expected results did we check them against the Python and Node.js verifiers. Both matched every expected result.

### 1.2 How we measured coverage

- **Result categories** We checked whether a test exercised every `outcome`, `status` and `reason` for each query type.
- **Mutation testing** We deliberately broke one rule or shifted a time boundary by one unit, then counted how many cases produced a different result. If none changed, we had found a gap. We specified 161 mutations by hand (21 for v0.1 and 140 for v0.2) and generated another 448 automatically.
- **Minimum core** We used an exact algorithm to find the fewest cases covering all the items above and proved that no smaller set would suffice.
- **Randomized differential testing** We changed one to three values at random in existing cases to generate 660,000 inputs and compared the results from the two language implementations.

### 1.3 Limitations

- Claude wrote both `verify_v02.py` and this set of test cases, so the two may share a misunderstanding. For a more independent check, Codex implemented `verify.mjs` and `verify_v02.mjs` directly from the specifications.
- “Minimum” applies only to the items measured in this report. Adding a rule requires a fresh calculation.
- Tests can establish whether an implementation follows the specification. They cannot establish whether the specification complies with the law.
- The repository does not yet include the programs used to generate and analyze the cases.

## 2. Coverage

### 2.1 Totals

| Test file | Valid cases | Malformed inputs |
| --- | ---: | ---: |
| `test-vectors-v0.1.json` (baseline) | 19 | 0 (additional tests built into the verifier) |
| `test-vectors-v0.1-extended.json` | 209 | 51 |
| `test-vectors-v0.2.json` (baseline) | 122 | 72 |
| `test-vectors-v0.2-extended.json` | 1,081 | 214 |
| **Total** | **1,431** | **337** |

The v0.2 extension covers five groups. It includes 434 cases on succession chains, 222 on executors and notices, 239 on collective decisions, 81 on private records and grounds for opening them, and 105 on emergency contacts and holds.

### 2.2 Results for v0.1

| Evidence axis | Result | Baseline | Extension |
| --- | --- | ---: | ---: |
| Credential Approval | `unknown` | 7 | 63 |
| | `supported` / `approve` | 8 | 81 |
| | `supported` / `decline` | 1 | 33 |
| | `conflicted` | 3 | 32 |
| Independent Confirmation | `unknown` | 17 | 114 |
| | `supported` / `approve` | 1 | 31 |
| | `supported` / `decline` | **0** | 8 |
| | `conflicted` | 1 | 56 |

Counting the two axes together with the five claims gives 61 result categories. The baseline covers 22. The combined suite covers all of them.

### 2.3 Results for v0.2

The total includes the baseline. Bold marks results entirely absent from the baseline.

| Query | Result | `reason` or further detail | Baseline | Total |
| --- | --- | --- | ---: | ---: |
| Action | `permitted` | `authority` | 30 | 241 |
| | | `opening` | 2 | 39 |
| | | `designated_contact` | 1 | 6 |
| | | `beneficiary` | 1 | 6 |
| | `refused` | `no_authority` | 18 | 154 |
| | | `authority_ended` | 6 | 58 |
| | | `endpoint_not_bound` | 2 | 35 |
| | | `purpose_locked` | 3 | 14 |
| | `suspended` | `hold` | 3 | 48 |
| | | `disputed_succession` | 5 | 18 |
| | | `recognition_refused` | 1 | 14 |
| | `executed_effect_pending` | `effective_not_known` | 3 | 42 |
| | | `published_not_known` | 3 | 35 |
| | `executed_after_notice` | `known_not_enforced` | 2 | 30 |
| Enforcement | `enforced` | | 4 | 26 |
| | `known` | | 1 | 21 |
| | `recognition_refused` | | 1 | 10 |
| | `unknown` | | 1 | 26 |
| Receipt | Verifiable, no subsequent change | Undisputed / disputed | 2 / 1 | 52 / 5 |
| | Verifiable, with subsequent changes | Undisputed / **disputed** | 2 / **0** | 67 / 1 |
| | Unverifiable | `not_yet_signed` | 1 | 8 |
| | | **`signature_invalid`** | **0** | 2 |
| | | `signature_unverified` | 1 | 3 |
| | | `not_bound_when_signed` | 1 | 10 |
| Notice | Available | Undisputed / disputed | 2 / 1 | 28 / 4 |
| | Unavailable | | 1 | 6 |
| Decision | `formed` | No conflict / cured | 6 / 1 | 57 / 22 |
| | `incomplete` | `approvals_missing`, no conflict / **cured** | 8 / **0** | 62 / 4 |
| | | `distinct_persons_required`, no conflict / **cured** | 1 / **0** | 6 / 1 |
| | `not_passed` | `mandatory_declined`, no conflict / **cured** / **unresolved** | 2 / **0** / **0** | 31 / 1 / 1 |
| | | `threshold_unreachable`, no conflict / **cured** / unresolved | 1 / **0** / 1 | 18 / 1 / 1 |
| | `conflict_unresolved` | `same_principal_both_sides` | 5 | 35 |

Including details such as combinations of powers in notices gives 50 result categories. The baseline covers 42 and the combined suite covers all 50. Counting results separately for each of the nine actions gives 116 categories. The baseline covers 51 and the combined suite again covers all of them.

### 2.4 Rejection conditions for malformed inputs

Expanding the field tables in §§3–5 of v0.2 gives 215 conditions that require rejection. The baseline covers 58 and the extension covers 192. Together they cover **all 215 conditions**. Each malformed input triggers just one condition, so at least 215 inputs are necessary. About 71 of the existing 286 inputs duplicate coverage.

### 2.5 Mutation coverage by rule

| Specification section | Mutations | Detected by baseline | Detected by combined suite |
| --- | ---: | ---: | ---: |
| v0.1 §5.1 Binding | 8 | 4 | 8 |
| v0.1 §5.2 Source classes | 2 | 2 | 2 |
| v0.1 §6 Two evidence axes | 7 | 6 | 7 |
| v0.1 §7 Overclaim Check | 4 | 3 | 4 |
| v0.2 §4.5 Interval boundaries | 2 | 2 | 2 |
| v0.2 §6.1 Bound units | 3 | 3 | 3 |
| v0.2 §6.2 Effective and disputed events | 6 | 6 | 6 |
| v0.2 §6.3 Settled state | 5 | 3 | 5 |
| v0.2 §6.4 Loss of authority | 1 | 1 | 1 |
| v0.2 §6.5 Designated contacts | 3 | 1 | 3 |
| v0.2 §6.6 Holds | 11 | 6 | 11 |
| v0.2 §7.1 Action | 44 | 30 | 44 |
| v0.2 §7.2 Enforcement | 6 | 5 | 6 |
| v0.2 §7.3 Receipt | 13 | 9 | 13 |
| v0.2 §7.4 Notice | 6 | 6 | 6 |
| v0.2 §7.5 Decision | 40 | 30 | 40 |
| **Total** | **161** | **117** | **161** |

## 3. What we learned after expanding the suite past 1,000 cases

### 3.1 Boundary cases the baseline missed

- **The exact instant** a contact designation or hold begins, an executor learns of an event or a notice is published, as well as the `until` boundary of a hold.
- The time at which an executor refuses recognition.
- An answer that belongs to another decision or governance unit.
- Whether the person who answered actually held the office.
- A receipt with an invalid signature being treated as verifiable.
- In v0.1, case sensitivity, leading and trailing whitespace, Unicode normalization and a response from the independent channel alone.

The first extension still missed more than a dozen rules. For example, it failed to catch a change that prevented someone with the power to present a receipt from reading it on that basis alone. It also missed two unrelated disputes occurring at the same time and an officeholder answering on behalf of a different governance unit. Mutation testing revealed these gaps, and we have since filled them. **A large test suite does not guarantee complete coverage.**

### 3.2 Rules covered by a single case

For each of the following 19 rules, only one case detects a change that breaks the rule. **Keep every one of these cases.**

| Section | Rule | Only case that detects the change |
| --- | --- | --- |
| §6.2 | A replacement can conflict with an event that establishes authority for the same unit | `T6-crossing` |
| §6.3 | The power to present a receipt alone suffices to read it | `A-corp-archive-reads` |
| §6.3 | General read access alone suffices to read a receipt | `A-corp-auditor-reads` |
| §6.5 | Even a disputed ruling invalidates a contact designation | `E-rival-Jin-halt-t46` |
| §6.6 | Assess the requester’s eligibility at the start of the hold | `E-invalid-too-early` |
| §6.6 | The contact’s time limit does not apply to someone who holds the power to halt | `E-holder-contact-t24` |
| §7.1 steps 2 and 3 | An applicable opening still takes precedence during a dispute | `D-death-heir-t45` |
| §7.1 step 2 | An opening applies only to the named governance unit | `D-other-estate` |
| §7.1 steps 3, 5 and 6 | Evaluate disputes, recognition and holds in that order (2 rules) | `E-refused-and-paused` |
| §7.1 step 6 | A hold also blocks changes to rules | `E-during-change_rules` |
| §7.1 step 6 | A hold affects only the named governance unit | `E-invalid-other-unit` |
| §7.2 | Do not report full enforcement before the event takes effect | `T1-early-report` |
| §7.5 step 1 | Exclude offices absent from the rule | `C-answer-other-office` |
| §7.5 step 1 | A person may not answer for an office they do not hold | `C-answer-claimed-office` |
| §7.5 step 1 | A term of office in another unit does not qualify | `C-answer-term-elsewhere` |
| §7.5 step 3 | A decline by any holder of an office counts as a decline by that office | `C-answer-two-holders-split` |
| §7.5 step 4 | Consent applies from the instant it is granted | `C-two-trusts-at-cutoff` |
| §7.5 step 5 | The assignment must include every mandatory office | `C-persons-required-same-distinct` |

### 3.3 Unreachable branches and redundant code

**The specifications have no unreachable branches.** Every result is reachable, and at least one case detects each manually specified rule mutation.

Of the 448 automatically generated mutations, 7 went undetected. Two involved duplicate key checks. In an actual run, the verifier rejects the entire file before those checks run. The other 5 involved redundant safeguards in the verifiers. Removing them left the results unchanged. They occur at lines 67, 293, 384 and 497 of `verify_v02.py` and line 97 of `verify.py`. None defines a rule, and keeping them does no harm.

## 4. Questions to settle first

### 4.1 Conflicting documents restore some powers to an old credential

Under §§6.2 and 6.3, disputed events have no effect on the settled state. Step 3 of §7.1 suspends only four actions during a dispute. They cover entering into commitments and making payments, changing rules, reading general records and using data. For other actions, the evaluator applies the state that preceded the dispute.

Both verifiers produced the following results.

| Scenario | With the first document alone | After a conflicting second document appears |
| --- | --- | --- |
| Someone uses a deceased person’s credential to read their diary | Refused (authority ended) | **Permitted** |
| Someone uses a deceased person’s credential to handle daily essentials | Refused (authority ended) | **Permitted** |
| A former manager presents a receipt | Refused (authority ended) | **Permitted** |

It may be reasonable to allow daily essentials and requests to halt during a dispute. Four existing cases expect that behavior. **Restoring access to private records is unjustified.** Presenting one more document that conflicts with the first can reopen a sealed diary.

**Recommendation** Add `read_private` to step 3 in v0.3. The four grounds for opening private records in step 2 would still take precedence. Legitimate routes such as a court order would remain available, as `D-death-heir-t45` already checks. There is a cost. If someone presents conflicting documents while the principal is still alive, even the principal’s request to read their own diary would first go to human review. We left this case out of the extension because the expected result itself remains in dispute.

### 4.2 “Non-whitespace character” lacks a precise definition

The specifications require at least one non-whitespace character in an identifier but do not define whitespace. Python rejects identifiers consisting solely of control characters in the range `U+001C` through `U+001F`. Node.js accepts them. These four characters accounted for **all 3,749 discrepancies** among the 660,000 randomized inputs. We found no other differences.

**Recommendation** In v0.3, define whitespace as the Unicode `White_Space` property plus those four characters, or prohibit control characters altogether.

### 4.3 Scenarios the current model cannot express

| Scenario | Reason | Current approach |
| --- | --- | --- |
| Expired consent or exemption | A consent record has only `granted_at` and no end time | Test consent granted after the fact and consent to an earlier version of the terms instead |
| Two groups must each meet a threshold, for example two of three directors and two of three members | A rule has only one threshold. A four-of-six rule would pass with three directors and one member | Record two separate decisions |
| A newly created governance unit has no predecessor | `replaces` cannot be empty | Listed in the previous stress-test report |
| A company in formation signs a receipt before registration | The result is `not_bound_when_signed` | Listed in the previous stress-test report |

## 5. Minimum core test suite

| Coverage target | v0.1 | v0.2 |
| --- | ---: | ---: |
| Result categories alone | 16 | 42 |
| Also cover manually specified rule changes and time boundaries | 21 | 74 |
| Also cover automatically generated mutations | **21** | **82** |
| Count results separately for each of the nine actions | — | 138 |

We proved that each count is the minimum for its target. These counts include only valid cases. **We recommend 21 + 82 = 103 cases.** Covering all v0.2 rejection conditions requires another 215 malformed inputs. We saved the 103 cases as separate test files and ran them through the verifiers in both languages. All passed. The appendix lists every identifier.

Under the same criteria, the 228 cases for v0.1 have 180 distinct patterns of fault detection. The 1,203 cases for v0.2 have 796. Each remaining case detects exactly the same problems as another case.

**We recommend keeping all 1,431 cases.** Running all checks takes about seven seconds. Removing cases would save little time and cost us redundancy. Dozens of cases currently cover many of the rules. The minimum core is useful for selecting examples for the specifications and for a first round of tests by third-party implementers.

## 6. What can be simplified

### 6.1 Specification fields and rules

**Safe simplifications with unchanged test results**

| Item | Test result | Recommendation |
| --- | --- | --- |
| `event_type`, `issuer`, `reference` and `private_reason` (change events) | Values changed in 717 cases, 0 results changed | Group these in one table of audit fields and state once that they do not affect the result. This is intentional. **Keep the fields** |
| `basis` and `reference` (openings), `reference` (reauthorizations) | Values changed in 92 and 25 cases respectively, 0 results changed | Same as above |
| Text of `refusal` and `filing` | Values changed in 196 and 33 cases respectively, 0 results changed | Specify that only the presence or absence of a value matters |
| `lifted_at` and `until` | Combined in 31 cases, 0 results changed | Use a single end time. If early release needs to be recorded, move that information to an audit field |
| `counterparties` fields `capacity` and `estate` | Values standardized in 92 cases, 0 results changed | Specify that the conflict-of-interest check uses only `principal` and `epoch` |
| `outcome`, `verifiable`, `status` (decisions) and `available` | Each can be derived entirely from `reason` or `effective_at` | Keep them in the output for readers. Define them in the specification using a single `reason` lookup table |
| Pairwise comparison of binding epochs (§5.2, constraint 1) | Comparing adjacent epochs alone is equivalent | Rewrite as “Adjacent binding epochs must not overlap” |
| Sequence defining the loss event (§6.4) | Equivalent after rewording | Use “the last event that caused the person to lose the power” |

The `relation` field does not affect the query result, but it lets the verifier reject inputs that grant a representative direct access to private records. **Keep this field.**

**Essential rules and the cases that fail when they change**

| Rule | Cases that fail when the rule is broken |
| --- | ---: |
| Change events establish new authority and end old authority (§6.3) | 202, 187 |
| Distinguish succession from conflict using `follows` (§6.2) | 201 |
| Distinguish never having held a power from having lost it (§7.1 step 4) | 148 |
| Determine whether the threshold has become unreachable (§7.5 step 6) | 148 |
| Check for a conflict of interest when the same principal is on both sides of a transaction (§7.5 step 4) | 66 |
| Distinguish actual enforcement, knowledge, publication and absence of publication (§7.1 step 4) | 58, 30, 35 |
| Check the grounds for opening private records (§7.1 step 2) | 39 |
| Apply holds (§7.1 step 6) | 48 |
| v0.1 reporting cutoff, detection of contradictions and the distinction between Credential Approval and Independent Confirmation | 44, 68, 61 |
| The four binding fields in v0.1 | 8 to 9 per field |

The 19 rules in §3.2 are also essential. They currently have less test coverage.

### 6.2 Descriptions of the 18 + 1 architecture

On the Traditional Chinese architecture page, the socket definitions total 2,434 characters. “Allocation between protocol interfaces and institutions” adds 1,966 characters. The test vectors touch only some of the sockets. They check the rules in the specifications and leave the wording on the architecture page untested.

| Socket | Characters in definition | What the specification tests cover | What to consider before cutting |
| --- | ---: | --- | --- |
| ⑰ Principal status change and governance succession | 255 | The four points in time, transfer of authority, specific property and private records | Tests cover the core rules. The explanation can be shorter |
| ⑥ Bilateral receipts and selective disclosure | 227 | All of v0.1 and receipt verification | **No tests** for multilingual versions, salts or retention periods |
| ⑧ End-to-end withdrawal and circuit breaker | 184 | Emergency contacts and holds | **No tests** for how withdrawal affects debts |
| ② Mutual identification | 170 | Binding epochs | **No tests** for identification itself |
| ⑫ Symmetric commitments and state confirmation | 144 | “Executed with legal effect undetermined” | **No tests** for the rest |
| ⑱ Governance capacity and collective decision | 143 | Decision rules, terms of office and conflicts of interest | Tests cover the core rules |
| ⑭ Independent identifier endpoint and receipt depository | 135 | Presenting a receipt after the endpoint has ended | **No tests** for switching providers |
| ⑪ Duty of loyalty | 119 | A beneficiary reading a receipt | **No tests** for the duty itself |
| ⑤ Data minimization and purpose limitation | 115 | Purpose locks and reauthorizations | **No tests** for the scope of disclosure |
| ① Chain of representation and ③ Bounded delegation | 98, 82 | Sources of authority and checks before execution | **No tests** for limits on amounts or number of uses |
| ④⑦⑨⑩⑬⑮⑯ and the +1 Cross-Cutting Standard Governance Framework | 72–132 | None | **No test coverage at all**. These require human review |

**Repeated concepts that can be condensed**

1. The statement in ⑰ that a change of governance authority holder does not automatically change the beneficiary conveys the same point as the statement in ⑪ that exercising governance authority on someone’s behalf does not make the holder the beneficiary. Keep the explanation in ⑪.
2. The statement in ⑥ that a receipt custodian presents receipts under ⑰ after the principal ceases to exist overlaps with the scope of transfer in ⑰. State it once.
3. The allocation table repeats most of the definitions. Replace the separate discussion with two labeled lines under each socket definition, one for the protocol interface and one for institutional support.
4. Three parts of the architecture page document the research process. The test for adoption over 30 years (about 2,400 characters), the review by four AI systems and the 48 candidate dimensions together account for about 3,200 characters, roughly one fifth of the page. Move them to `docs/` and leave links on the architecture page.

**Sockets to keep separate**

- **⑰ and ⑱** The former deals with a change of governance authority holder. The latter asks whether a decision was formed. The v0.2 tests cover them separately. Combining them would make it harder to explain which rule failed.
- **⑦ and ⑯** Responsibility for a provider’s own rules differs from responsibility for public-law orders. With no tests for either, any decision to combine them requires human judgment.

### 6.3 Website cases and navigation

| Measure | Result |
| --- | --- |
| Sockets covered by the 14 home page cases | All 18 + 1 |
| Minimum number of cases for full coverage | **7 cases** |
| Possible combinations | 01, 03, 07, 08, 10, 13, 14 or 01, 03, 08, 09, 10, 11, 14 |
| Sockets illustrated by only one case | ② in 01, ⑮ in 03, ⑬ in 08, ⑯ in 10, ⑱ in 14 |
| Stories told on both the home page and the cases page | 13 cases, with only 3% to 16% overlap in six-character sequences |
| Main content length in Chinese characters | Home page 11,352, cases page 8,884, architecture page 15,892, specification pages 8,629 and 16,621 |

The home page and the cases page tell the same stories in different words. Readers still have to read each story twice, and editors have to update it in two places. This accounts for more duplication than anything else on the site.

**What can be simplified**

1. Expand only 7 cases on the home page. We recommend the first combination, covering a hotel refund, a folding keyboard, containing losses from unauthorized charges, a sudden drop in search rankings, a closure order, death and succession, and a transaction between two trusts. For the other 7, keep only the titles on the home page and link to the cases page.
2. Tell each story in full on one page. Keep a single sentence and a link on the other.
3. The architecture diagram and baseline explanation on the home page run to about 2,300 characters. General readers can skip this material. Move it to the architecture page.

**What must stay**

- Keep cases 01, 03, 08, 10 and 14. Removing any one of these five would leave a socket without an everyday example.
- `tools/check.py` checks case numbers, titles, groups, anchors and correspondence between the two language editions. Reducing the number of cases requires updating these checks at the same time. Otherwise they will fail. A failure signals a structural change and says nothing about the merits of the cut.
- No automated test assesses the content of the 14 home page cases. We still need people to read them and tell us whether they are clear.

## 7. Recommended order of work

1. Settle the issues in §§4.1 and 4.2 first. Document the decisions in the v0.3 draft and add test cases.
2. Simplify the specification text as proposed in §6.1. After each edit, run `python3 -B tools/check.py` and both Node.js verifiers. If fields are combined, convert the test file format at the same time.
3. Follow §6.2 to move the research history out of the architecture page and consolidate repeated socket explanations. Have a person review the changes.
4. Simplify the home page as proposed in §6.3. Ask at least one person who has never seen the site to read it.

## Appendix. Minimum core of 103 cases

**v0.1 (21 cases)**

`G02-7`, `G03-3`, `G04-3`, `G05-7`, `G06-8`, `G07-7`, `G08-3`, `G09-7`, `G10-3`, `G11-8`, `G12-7`, `G13-8`, `G14-8`, `G15-7`, `G16-3`, `I-agent-opposes`, `E-principal-case`, `E-case_id-fullwidth`, `E-terms-fullwidth`, `E-decision_id-leading-space`, `E-joined-shifted`

**v0.2 (82 cases)**

`T1-full-report`, `T1-early-report`, `T2b-expired`, `T4-invalid`, `T6-former`, `T6-essential`, `T6-crossing`, `T7-unpublished`, `T7-disputed`, `T8-pay`, `T8-essential`, `T8-guardian`, `Q2-wrong-kind`, `Q2-other-terms`, `Q2-late`, `Q5-allowed`, `Q5-deputy`, `Q-unreachable`, `Q-recused`, `Q-mandatory`, `Q-order-refusal`, `Q6`, `Q6-instruct`, `R2`, `R2-unbound`, `A-life-father-commit-t700`, `A-corp-notice-C5`, `A-corp-lock-from-NewCo-clients-service-t310`, `A-corp-lock-from-NewCo-clients-research-t330`, `A-trust-alder-A-t103`, `A-seizure-account-bank-t301`, `A-seizure-account-bank-t303`, `A-number-receipt-4-s299`, `A-car-sister-after`, `A-car-friend-now`, `A-rival-receipt-t250`, `B-ruling-receipt-s20-t20`, `B-seizure-report-all-t20`, `B-signature-invalid-s1`, `B-signature-unverified-s1`, `B-two-grants-t13`, `C-persons-required-same-distinct`, `C-two-trusts-at-cutoff`, `C-two-trusts-wrong-unit`, `C-two-trusts-wrong-decision`, `C-order-cured-declined`, `C-order-unresolved-declined`, `C-order-unresolved-contradictory`, `C-joint-decision-t5`, `C-beneficiary-limits-ended`, `C-answer-term-elsewhere`, `C-answer-other-office`, `C-answer-claimed-office`, `C-answer-two-holders-split`, `D-separate-guardian-diary`, `D-other-estate`, `D-death-heir-t45`, `E-holder-contact-t24`, `E-after-ruling-t30`, `E-invalid-too-early`, `E-invalid-lifted-at-start`, `E-invalid-other-unit`, `E-during-change_rules`, `E-many-t22`, `E-rival-Jin-halt-t46`, `A-corp-archive-reads`, `A-corp-auditor-reads`, `A-rival-two-disputes-vera`, `A-rival-two-disputes-wrong-unit`, `A-rival-two-disputes-reader-commit`, `A-trust-receipt-old-unit-reused`, `A-trust-receipt-new-unit-disputed`, `C-answer-former-and-current`, `C-answer-two-decisions-buy`, `E-other-unit-ruling`, `E-refused-and-paused`, `A-whole-extract-after`, `C-whole-extract-decision`, `A-number-unrelated-first`, `C-order-cured-one-person`, `C-order-cured-unreachable`, `B-notice-commit-only`
