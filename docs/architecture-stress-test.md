# AI Socket Architecture Stress Test: 28 Cases on Principal Life Cycles and Nonconsumer Disputes

[Traditional Chinese](architecture-stress-test.zh-TW.md)

**Author** Ian Chou (ianTPE) · **Research report · 2026-12-27 · Second edition: cross-reviewed by agy, Codex, Kimi and Kilo (see Section 7), not reviewed by a legal professional**

Copyright (c) 2026 Ian Chou (ianTPE). AI Socket Original Research. Licensed under CC BY-NC-ND 4.0.

**Cases**: 28 cases drafted by agy. **Analysis and rulings**: Claude. **Second-round review**: Codex, Kimi and Kilo, with questions and compilation by agy. **Version tested**: commit `aaeae0c` on `main`, judged on the wording of [`framework.html`](../framework.html) and [`spec` v0.1](../spec/ai-socket-evidence-verification-v0.1.md) at that commit. Section 8 separately tests 16 new areas against the `18+1` version (`b41ffa5`).

**About this edition**: The report was written in Traditional Chinese and analyzed the Chinese edition of the site. Quotations of the site below use the English edition at the same commit.

## 0. Conclusions

> **Update after cross-review**: The ruling changed from `17+1` to a **conditional `18+1`**. ⑰ stays whole. A separate candidate, socket ⑱ “Governance Capacity and Collective Decision,” is added, and the role definitions gain “governance unit” and “beneficiary.” Whether to adopt ⑱ depends on executable tests in Spec v0.2. The execution record in 7.8 gives the result. A later test of 16 new areas found no case that needs a socket ⑲. Section 8 states the limits of that finding. What follows is the first-round conclusion. Section 7 contains the corrections.

- Of the 28 cases, **4 are already covered by the existing text, 14 require amendments to existing sockets, and 10 expose the same new structural boundary**.
- Those 10 cases share one cause. The existing text assumes that the principal always exists, has legal capacity and can exercise authority governance itself. Death, guardianship, insolvency, merger, division and liquidation all defeat that assumption.
- **The recommendation is Option A: add socket ⑰, “Principal Status Change and Governance Succession.”** At first it is listed only as “Proposal · awaiting test.”
- Whether or not ⑰ is added, one sentence on the current architecture page is confirmed to be wrong and must be corrected first (see 4.1).
- The current verifier gives an easily misread result when a legal entity requires two signatures. An actual run confirmed this (see B2).

## 1. Method and limits

### 1.1 Classification criteria

The criteria were fixed before any case was judged. A case that fits two classes takes the heavier one, and the other amendments it needs are listed as well.

| Class | Criterion |
| --- | --- |
| `[Already covered]` | The existing text already answers the architectural question. What remains is a choice of legal policy, or something technology cannot do in any event. |
| `[Amend existing sockets]` | A socket already carries the responsibility and lacks only a trigger, a field or a class of persons it applies to. The amendment leaves the socket’s subject unchanged. |
| `[New structural boundary]` | Three conditions hold together: (1) no socket says who is responsible; (2) one external event must change the state of three or more sockets at once; (3) a protocol interface and an institutional counterpart can each be written down. |

### 1.2 How to read the results

1. **The proportions are not rates of occurrence.** The cases are hard problems chosen on purpose. 10 out of 28 does not mean that “the architecture has a 36 percent gap.”
2. **The analyst is not neutral.** Claude rewrote the formal wording under test, and some omissions may come from that rewrite. Other AI systems have completed one round of review (see Section 7).
3. **The law is used only to locate problems.** Examples rely mainly on Taiwan law, supplemented by material from the United States, the European Union and Germany. The provisions were checked against public texts (see Appendix B), but this report is not legal advice.
4. **Only the text was tested, not a product.** No product yet implements 16+1, so “covered” means only that the text says so.

### 1.3 Five premises in the questions that need correcting first

| What the question says | Correction |
| --- | --- |
| A4 and C1 require “switching the object of the duty of loyalty” | **The principal whose interests are protected has not changed. The person entitled to give instructions has.** Neither a guardian nor an insolvency trustee is a new principal. If ⑪ were redirected to the person taking over, the agent might help that person profit at the principal’s expense. |
| C2 uses an “automatic stay” to stop the debtor’s own scheduled payments | Section 362 of the US Bankruptcy Code mainly restrains others from collecting against the debtor. Payments the debtor makes after the case begins fall under Section 549 and other provisions. The two must be blocked at different points. |
| The private memories in A6 “cannot be inherited” | Jurisdictions differ. In 2018 the German Federal Court of Justice (III ZR 183/17) held that the contract for a social media account passes to the heirs, who may access it. An architecture can provide separate paths but cannot assume the answer. |
| A5 treats “bankruptcy/rehabilitation/liquidation” as one thing | Taiwan’s consumer debt clearance distinguishes rehabilitation from liquidation. The express rule that the debtor loses the right to manage and dispose of property (Article 94) belongs to liquidation. The two cannot share one scope of freeze. |
| The counterparty in E4 must apply for unsealing to see the exemption clause | Both sides of a bilateral receipt already hold the full contents, and the counterparty can disclose that field itself. A real conflict arises only with an internal receipt, or a receipt to which the applicant is not a party. |

### 1.4 The shared assumption in the existing text

In the Chinese editions of the architecture page, specification, case page, home page and essay page, the words for death, inheritance, guardianship, bankruptcy, reorganization, merger, division, liquidation, minority, divorce, joint signature, removal from office and takeover each appear **0** times.

More importantly, the subject of the relevant sockets is always a principal who can act:

- ③ “**The principal** limits, in verifiable form, the actions … allowed to the agent.”
- ⑧ “**The principal** can set limits, request a stop or withdraw a delegation at any stage.”
- ⑭ “**The principal can still exercise its rights** and continue open matters after changing providers or after a provider closes.”

⑭ deals with a provider that disappears. It does not deal with a principal that disappears, splits or loses the power of disposition.

## 2. Case-by-case stress test

### A. Life cycle of natural persons and changes in legal status

#### A1 A minor comes of age

- **Topology and issue**: The child is the principal and the parents are the statutory representatives. On the day of majority (age 18 in Taiwan) the parents’ governance authority ends by law, while the standing rules and inferred preferences set earlier keep running.
- **Covered by the existing `16+1`**: ③ can set the duration to end on the day of majority. The section on revocation and derived results already requires existing inferences and new inferences to be handled separately (Domain 1).
- **Gap or internal conflict**: The architecture page states that “a natural person exercises authority governance directly.” That excludes statutory representatives and **directly contradicts the situation of a minor**. Nor does the text say when the parents lose the right to read, or which rules the adult child must confirm again. What the parents have already seen cannot be taken back by technical means.
- **Classification**: `[New structural boundary]`. ①③⑤⑭ also need amendment. Suggested default: standing rules expire, derived preferences are disabled until the principal chooses, and receipts for contracts already formed are kept as they are.

#### A2 Conflicting instructions from joint principals

- **Topology and issue**: Two principals share a resource and one agent. One authorizes a disposition while the other asks for a stop.
- **Covered by the existing `16+1`**: ⑧ records the delivery of a stop request separately from its taking effect. ③ requires the executor to verify again before execution (Domains 1 and 3).
- **Gap or internal conflict**: There is no decision rule for “joint principals.” Under ⑪ the agent protects “the principal’s interests,” but ⑪ has no answer when the interests of two principals conflict. Articles 819 and 828 of Taiwan’s Civil Code generally require the consent of all co-owners to dispose of jointly held property. Other jurisdictions or contracts may differ.
- **Classification**: `[Amend existing sockets]` ①③⑧⑪. Suggested default: either principal may pause, a disposition follows the threshold agreed in advance, and lifting a pause follows the same threshold. In a conflict the agent may only pause and notify both, and must not take sides.

#### A3 Dividing the depository on divorce or the end of a partnership

- **Topology and issue**: Two joint principals end their relationship. The shared depository contains receipts for joint contracts, each person’s private fields, and memories formed from both persons’ data.
- **Covered by the existing `16+1`**: Field-level disclosure under ⑥ can hand over only what is needed. ⑤ limits recipients and purposes (Domains 1 and 2).
- **Gap or internal conflict**: ⑭ assumes one depository for one principal and has no rule for division. Shared memories and inferences cannot be split cleanly in two. Where both persons already had access, **no technical means can make either forget what was read**.
- **Classification**: `[New structural boundary]`. ⑤⑥⑭ also need amendment. Suggested default: each side keeps a copy of joint contract receipts, private fields return only to the person who supplied them, and shared inferences are disabled and not transferred.

#### A4 Incapacity and takeover by a guardian

- **Topology and issue**: The principal loses decision-making capacity, and a guardian chosen in advance or appointed by a court takes over. The principal had earlier sealed some private memories unrelated to property.
- **Covered by the existing `16+1`**: The four permissions for work, information, inference and memory are independent of one another. A guardian who obtains authority over property does not thereby obtain authority over memory. ⑪ forbids reading private letters in order to guess (Domain 1).
- **Gap or internal conflict**: There is no takeover document, no upper limit on scope and no advance sealing instruction. A gap in time separates actual incapacity from a court’s declaration, and the agent **must not decide on its own that the principal has lost capacity**. In Taiwan an agreement on voluntary guardianship must be notarized and takes effect only when guardianship is declared.
- **Classification**: `[New structural boundary]`. ①③⑤⑪⑭ also need amendment. The person whose interests are protected is always the ward. If a guardian’s instruction conflicts with the ward’s interests, the agent should refuse and refer the matter to the court or supervisory body. During the gap it continues only existing everyday delegations and accepts no new major dispositions.

#### A5 Liquidation or rehabilitation of a natural person

- **Topology and issue**: The debtor enters a debt clearance process. The power to dispose of some property is restricted, while the principal must still arrange daily life.
- **Covered by the existing `16+1`**: ③ can narrow amounts and types of action. Reverification under ③ can block a payment outside the scope (Domains 1 and 3).
- **Gap or internal conflict**: Governance authority is **split between two persons** by class of property, while the existing text imagines a single holder. ④ is triggered when “a credential is misused or a serious anomaly occurs,” which does not include a court ruling. No field marks exempt property or daily necessities.
- **Classification**: `[New structural boundary]`. ①③④⑧⑭ also need amendment. The scope of a freeze must follow the ruling. A blanket stop would cut off medical care, rent and communications.

#### A6 Death, inheritance and execution of a will

- **Topology and issue**: The principal dies while the agent is still running. Contract and financial receipts, private memories and third-party data share one depository.
- **Covered by the existing `16+1`**: ⑭ keeps receipts from disappearing with a provider. During the statutory dispute-retention period, necessary receipt fields prevail over a right to delete (⑥).
- **Gap or internal conflict**: Only the principal can invoke ⑧, so after death no one can press stop. ⑪ applies only “while the agency relationship lasts.” Yet an immediate full stop is not necessarily right either. Where termination would harm the mandator’s interests, Article 551 of Taiwan’s Civil Code requires the mandatary to continue until someone takes over. Whether the rules on mandate apply to an AI service contract is a question for a lawyer.
- **Classification**: `[New structural boundary]`. ①⑤⑥⑧⑪⑭ also need amendment. Suggested default: make no new commitments and take only protective steps. Financial receipts go to the executor of the will or the heirs. Private memories are sealed first, then handled under the will and the applicable law. They are neither transferred nor destroyed automatically.

### B. Internal governance and reorganization of legal entities

#### B1 Removal of an officer and apparent authority

- **Topology and issue**: A purchasing officer is removed. The standing rules set during the officer’s term remain in effect, negotiations are still under way, and the counterparty still relies on the old chain of representation.
- **Covered by the existing `16+1`**: ① requires the chain to lead back to an authorized representative or an internal authorization. The architecture page requires a record of who acted and on what authority. ③ verifies again before execution. `available_at` in the specification already asks what evidence was available at the time (Domains 1–3).
- **Gap or internal conflict**: ① has no time of query for the state of an authority and no notice of revocation. Nor does the text say whether a standing rule belongs to the company or to the officer personally. An actual run of Spec v0.1, with the officer removed at time 3 and approving at time 5 with an unrevoked credential, returns `supported/approve`. That conforms to the specification but **does not mean the officer still had authority**.
- **Classification**: `[Amend existing sockets]` ①③⑧. The company still has a superior organ that can revoke authority, so no new boundary is needed. Whether the counterparty is protected depends on the rules on apparent authority and good-faith third parties (Articles 107 and 169 of Taiwan’s Civil Code).

#### B2 Joint signatures for a legal entity, and a personal AI that signs for its user

- **Topology and issue**: A contract needs the signatures of both the chief financial officer (CFO) and the chief legal officer (CLO). The CLO’s personal AI pressed approve on the CLO’s behalf.
- **Covered by the existing `16+1`**: Internal approval receipts under ⑥ and the internal authorization under ①. The second axis of the specification can show that independent confirmation is missing, and its Section 10 acknowledges that a credential cannot prove who operated it (Domain 1).
- **Gap or internal conflict**: The specification has no field for a signer or a signing threshold (quorum). Actual runs give the following results:

  | Input | First axis | Problem |
  | --- | --- | --- |
  | `principal` is the company, only the CFO approves | `supported/approve` | **One signature is missing, yet the evidence appears to support approval** |
  | `principal` is the company, one approves and one declines | `conflicted` | Under the company’s rules this is “not passed,” not contradictory evidence |
  | Queried person by person, the CLO has only a credential | `supported/approve`, second axis `unknown` | The finding is reasonable, but under Section 3 the “principal” is the company, not the CLO |

  The specification requires the evidence preparer to confirm the trust premises first, so the program is not wrong. But the specification does not warn the preparer that a single signature must not be entered as the company’s approval.
- **Classification**: `[Amend existing sockets]` ①⑥, and list for Spec v0.2. For v0.1, a known limit can be added to Section 10 without touching Sections 5–7.

#### B3 Absorption merger and the purpose firewall

- **Topology and issue**: A merges into B. B succeeds to A’s endpoints, receipts and open matters as a whole. A had promised its customers a purpose lock.
- **Covered by the existing `16+1`**: ⑤ already limits purposes and recipients. Universal succession includes obligations, so **in principle B is also legally bound by the purpose lock** (Article 24 of Taiwan’s Business Mergers and Acquisitions Act).
- **Gap or internal conflict**: ⑤ does not say that the lock travels with the data. ⑭ has no rule for merging two identifier endpoints and does not say how receipts signed by A are verified after A ceases to exist. Once data has been mixed into B’s model, **no technical means can prove that it was removed**. The text makes the same admission about provider migration.
- **Classification**: `[New structural boundary]`. ①⑤⑥⑭ also need amendment. A’s data should first be stored in its own partition. Inference for another purpose requires new consent from the original grantor or a legal basis.

#### B4 Division or sale of a business unit

- **Topology and issue**: A parent company transfers a business unit to Company C. One depository mixes both sides’ receipts, salts, delegations and customer grants.
- **Covered by the existing `16+1`**: Handoff of open matters under ⑭, and the rule to “hand over only the facts, goals and constraints the principal has stated.” Minimal disclosure under ⑤ (Domains 1 and 2).
- **Gap or internal conflict**: ⑭ hands over all of one principal’s data and does not divide it by line of business. There is no rule of attribution for contracts, shared limits or shared customer grants that span both units.
- **Classification**: `[New structural boundary]`. ①③⑤⑥⑭ also need amendment. Original receipts must not be rewritten. A record of the transfer may only be attached. Items of unclear attribution are first sealed jointly, and the parent company must not decide alone.

#### B5 A corporate group sharing one provider

- **Topology and issue**: A parent and its subsidiaries use the same provider, perhaps one the parent operates. The companies’ memories and inferences may be commingled.
- **Covered by the existing `16+1`**: The architecture page states that “every principal, whether a natural person or a legal entity, has its own” internal governance domain. A parent and a subsidiary are different legal entities, so sending data within the group is **disclosure to another principal** and ⑤ applies. Use of memory across agents is also among the 48 authorization checks (Domains 1 and 2).
- **Gap or internal conflict**: No architectural gap. The technical limit is that no outsider can verify whether data is commingled inside a model. Whether the companies’ legal personalities have been confused is a matter for company law and the courts.
- **Classification**: `[Already covered]`. A sentence saying that “one group is not one principal” could be added, but the conclusion is the same without it.

#### B6 Handover after a management committee election

- **Topology and issue**: The body continues to exist while its representative changes regularly. Accounts and receipts, however, often sit on the former representative’s personal device.
- **Covered by the existing `16+1`**: The chain of representation in ①, the duration in ③, and the requirement to record who acted and on what authority (Domain 1).
- **Gap or internal conflict**: ⑭ requires independence only from the provider and **does not require independence from a representative’s personal account**. If the former representative refuses to hand over, or the election is disputed, the protocol cannot decide who won. Articles 20 and 29 of Taiwan’s Condominium Administration Act already contain rules on handover and deemed removal that can serve as the institutional counterpart.
- **Classification**: `[Amend existing sockets]` ①③⑭. The principal has not changed and the body’s decision-making organ still exists, so no new boundary is needed.

### C. Reorganization, insolvency and liquidation of legal entities

#### C1 Insolvency of the principal and takeover by a trustee

- **Topology and issue**: This is the reverse of Case 06. Here **the principal itself is insolvent**. The former management holds the governance keys, and the court-appointed insolvency trustee must obtain control.
- **Covered by the existing `16+1`**: Reverification at the point of execution under ③ can refuse the former management once the executor has been notified. ⑭ keeps the depository from disappearing with a provider (Domains 1 and 3).
- **Gap or internal conflict**: Unilateral termination under ⑭ is started by “the principal,” and the people able to act in the principal’s name at that moment are the very management to be excluded. **Under the existing text the former management can still change providers in the principal’s name and take the depository with it, and nothing in the protocol prevents this.** The text has no takeover document, no switching sequence and no procedure for a refusal to hand over.
- **Classification**: `[New structural boundary]`. ①③④⑧⑪⑭ also need amendment. The company is still the principal. The interests ⑪ protects are determined by insolvency law and are not the trustee’s personal interests. If a self-hosted entity refuses to hand over, the protocol can only block new actions at external executors. Obtaining internal data still requires compulsory enforcement.

#### C2 An insolvency freeze and routine scheduled payments

- **Topology and issue**: When the ruling takes effect, hundreds of automatic payments and renewals are still pending. Some are paid by the debtor and some are collected by creditors.
- **Covered by the existing `16+1`**: ⑧ can stop queued delegations. ③ can check again at the point of payment (Domains 1 and 3).
- **Gap or internal conflict**: ⑧ is started by the principal and ④ by misuse or an anomaly. **Neither includes a court ruling.** The protocol also cannot guarantee an “instant” stop everywhere and can rely only on when each executor was notified. A full stop might also interrupt insurance, electricity and security services.
- **Classification**: `[Amend existing sockets]` ③④⑧. Domain 1 stops payments the debtor makes. The payment institution refuses creditor collections in Domain 3. Expenses needed to preserve the value of the estate are listed separately and confirmed by the trustee. Disputed payments around the effective time are only marked with their times, and the court decides whether they can be avoided.

#### C3 Moving assets and deleting records before insolvency

- **Topology and issue**: The former management orders its own agent to move assets and delete internal records. The credentials are genuine and the chain of authority is complete.
- **Covered by the existing `16+1`**: **The external half holds.** Counterparties and banks keep their own receipts and execution records (⑥⑫). Where an outside provider is used, it also keeps internal approval receipts (⑥).
- **Gap or internal conflict**: **The internal half does not hold.** Self-hosted records can be deleted wholesale. ④ will not start, because no credential was misused and no one inside will report it. ⑪ stops at the law, so the agent may refuse, but the management can switch to other tools.
- **Classification**: `[Amend existing sockets]` ④⑥. Internal records could be hashed regularly and the hashes witnessed externally, so that deletion **can be detected**, although the contents cannot be restored. Requiring the agent to report automatically is not recommended. It would undermine the trust on which ⑪ rests and exceed the existing grant.

#### C4 Reorganization of the counterparty and the option over the contract

- **Topology and issue**: Our side has prepaid, and the counterparty enters reorganization. The trustee has not decided whether to perform or reject an executory contract.
- **Covered by the existing `16+1`**: ⑥ proves the payment and the terms. ⑫ records acceptance, performance and refund separately (Domains 2 and 3).
- **Gap or internal conflict**: ⑫ provides that “a missed deadline automatically produces a delay record,” but a pause during a statutory process is not necessarily a breach. An automatic finding of delay could trigger a wrongful termination. Deadlines vary by jurisdiction. Section 365 of the US Bankruptcy Code lets the counterparty ask the court to set one.
- **Classification**: `[Amend existing sockets]` ⑫. Add a “lawfully suspended” state that records the basis, the start and the next decision deadline, and remind the principal to file a claim. Whether the prepayment can be recovered is a matter of distribution in insolvency. ⑩ cannot promise priority.

#### C5 Ending the endpoint and keeping receipts after a legal entity ceases to exist

- **Topology and issue**: Liquidation is complete and the legal entity no longer exists. The agent must not act externally again, while the receipts and the entity’s own salts must be kept for many years.
- **Covered by the existing `16+1`**: Under ⑥ each side holds its own receipt, so the other side does not lose its evidence at once. ⑨ already offers a public custody option (Domains 2 and 5).
- **Gap or internal conflict**: The holder of the rights in ⑭ no longer exists, so **the receipts have no lawful holder**, and there is no “ended” state for an endpoint. The rule in ④ that fields are “destroyed with their salts when the period ends” applies only to forensic preservation. No retention period is stated for ordinary receipts. Article 332 of Taiwan’s Company Act already offers a model. Books and documents are kept for ten years from the filing of the completed liquidation, by a custodian the court appoints.
- **Classification**: `[New structural boundary]`. ①④⑥⑧⑭ also need amendment. A receipt custodian may only present existing receipts and must not contract, change rules or start inference.

### D. Multi-hop subdelegation and multiparty contracts

#### D1 Verification and redaction across four hops

- **Topology and issue**: Principal → general contractor → regional subcontractor → final executor. The final executor must confirm its authority, while the intermediate levels do not want to reveal upstream prices or customers.
- **Covered by the existing `16+1`**: ① provides for minimal disclosure in ordinary use. The two supplementary rules already state that **the scope of authority is itself protected information**, and that a presentation for verification proves only what that interaction requires (③⑤).
- **Gap or internal conflict**: None for a single path. Each level issues a credential of narrower scope, and the final executor checks that the chain is valid and what its own limit is, without seeing anyone’s margin. If the law requires the final executor to know the end customer, the legal requirement governs.
- **Classification**: `[Already covered]`. Control of the total when one delegation is split among several parties is included in the amendments for D2.

#### D2 Insolvency or withdrawal of an intermediate node

- **Topology and issue**: The regional subcontractor becomes insolvent or withdraws its subdelegation midway. The principal and the final executor have no receipt directly between them, and the final executor may already have started work.
- **Covered by the existing `16+1`**: ⑧ records the delivery of a stop request and its taking effect. ③ makes the final executor verify again before the next execution. ⑥⑫ keep the records of each leg (Domains 2 and 3).
- **Gap or internal conflict**: Nothing says whether an upstream withdrawal passes downstream, and there is no alternative notice when an intermediate node cannot be reached. Receipts exist only between adjacent parties, so the two ends cannot be compared. When one limit is split among several parties, no one knows the total used.
- **Classification**: `[Amend existing sockets]` ①③⑥⑧. Each hop records the hash of the previous hop’s receipt and an endpoint for withdrawal notices. After the upstream authority fails, no new work may start, and completed work is recorded as it is. Whether the final executor can claim payment directly from the principal depends on contract and law.

#### D3 Interlocking exchange among three or more parties

- **Topology and issue**: The conditions of a buyer, a seller and an escrow agent or inspector interlock. All must take effect or none may.
- **Covered by the existing `16+1`**: ⑥ can produce three pairwise receipts. In an actual run of Spec v0.1, with the three parties queried separately under the same `terms`, the verifier correctly shows that **the escrow agent has not yet approved**. For evidence of approval it is adequate.
- **Gap or internal conflict**: Three bilateral receipts cannot prove that the three parties saw the same version of the terms, nor can they express “partly complete.” ⑫ covers deadlines between two parties only and has no rule for reversal after a deadline passes. True atomicity across institutions still needs a common escrow agent or a single ledger. Receipts alone cannot provide it.
- **Classification**: `[Amend existing sockets]` ⑥⑫. Extend ⑥ to multiparty receipts in which every participant signs the same hash of the terms and the same list of roles. Add three states to ⑫: waiting, completed by all, and reversed.

#### D4 Agents privately trading reserve prices

- **Topology and issue**: Outside the contract process, the staff or agents of a buyer and a seller exchange hints about reserve prices, to the detriment of their own companies.
- **Covered by the existing `16+1`**: ⑪ requires an agent to protect the interests of its own principal only. A supplementary rule forbids disclosing the scope of authority without consent. Section 8 of the specification already records an agent revealing that it could decide by itself (Domains 1 and 2).
- **Gap or internal conflict**: No gap in the rules. The technical limit is that **a protocol can check only messages that enter the record**. It cannot see private messages, oral agreements or a price figure chosen as a signal.
- **Classification**: `[Already covered]`. Detection depends on internal audit, staff rotation and law enforcement. Article 87 of Taiwan’s Government Procurement Act already punishes agreements that affect price competition. No one should claim that ⑥ prevents bid rigging.

### E. Conflicts between jurisdictions and public authority

#### E1 Directly conflicting mandatory rules of two countries

- **Topology and issue**: Country A orders data to be preserved and delivered for 90 days. Country B forbids cross-border delivery and orders immediate deletion.
- **Covered by the existing `16+1`**: ⑯ marks every conflict between jurisdictions “unverified” and refers it to a person. ④ requires a definite period and independent review (Domain 5).
- **Gap or internal conflict**: The dispute table says that local law decides in the end, which gives no answer when two “local” laws are opposed. ④ does not separate **preservation** from **delivery**, and a receipt has no field for storage location or jurisdiction. Some conflicts can be reduced. Article 17(3) GDPR has an exception for legal claims, and Article 48 requires a basis such as an international agreement. **There may still be no course of action that is lawful in both countries.**
- **Classification**: `[Amend existing sockets]` ④⑥⑯. First preserve the data where it is, prohibit its use, keep it from leaving the country for now, record both orders with their deadlines, and refer the matter to people and the courts. If Country B forbids even preservation, the protocol must not claim compliance.

#### E2 A foreign platform refuses to recognize a takeover or a domestic order

- **Topology and issue**: A dominant platform does not recognize the documents of a domestic insolvency trustee or heir, and refuses to apply domestic orders or initial compensation.
- **Covered by the existing `16+1`**: All three factors for Domain 4 are met. ⑭ provides that a party refusing a new provider must give reasons, suspend deadlines and must not cancel orders or forfeit payments.
- **Gap or internal conflict**: ⑭ protects only a new **provider**, not a new **governance authority holder**. ⑯ and ⑩ can supply only version checks and an institutional interface. **They cannot create extraterritorial effect.** Recognition of foreign insolvency proceedings depends on whether each country has adopted a mechanism such as the UNCITRAL Model Law. Article 4 of Taiwan’s Bankruptcy Act also provides that a foreign declaration of bankruptcy has no effect on property in Taiwan.
- **Classification**: `[New structural boundary]`. ①③⑭ also need amendment. The new socket can only require the platform to give reasons, preserve the status quo and provide a human contact. Even with ⑰, the platform may lawfully refuse.

#### E3 An administrative agency as both principal and executor

- **Topology and issue**: An agency uses AI to help grant subsidies or make administrative decisions. The agency sets the rules, holds the records and makes the decision.
- **Covered by the existing `16+1`**: The architecture page expressly names **government offices** among the counterparties to which Domain 4 usually applies, so ⑦⑬ apply. ⑨ provides a human channel.
- **Gap or internal conflict**: The institutional counterpart of ⑬ is “regulatory replay audits,” but here **the regulator is the party being audited**. ⑦ is not linked to the reasons for a decision, the version of the rules applied or the period for appeal. Article 96 of Taiwan’s Administrative Procedure Act requires reasons and remedies to be stated, while Article 97 exempts some automated decisions from stating reasons. It cannot be assumed that reasons will always be given.
- **Classification**: `[Amend existing sockets]` ⑦⑬. The auditor must be independent of the agency that made the decision. The receipt carries the rule version, inputs that can be rerun, the period for appeal and the body that receives it. A rerun does not replace an administrative appeal or judicial review.

#### E4 Partial disclosure and full unsealing in arbitration

- **Topology and issue**: One party discloses only some fields. The other claims that the redacted part contains an exemption clause and asks for the whole record to be unsealed.
- **Covered by the existing `16+1`**: ⑥ requires redacted fields to be shown and allows only the statement “signatures verified and contents unaltered.” The dispute table already includes unsealing through a dispute procedure (Domains 2 and 5).
- **Gap or internal conflict**: No gap. With a bilateral receipt, the counterparty can disclose the field it holds itself. With an internal receipt or someone else’s contract, the tribunal decides. Article 3 of the 2020 IBA Rules on the Taking of Evidence allows prior review by an independent expert bound to confidentiality, and Article 9 lets a tribunal draw an adverse inference from an unjustified failure to produce.
- **Classification**: `[Already covered]`. The protocol shows which field is missing. The tribunal decides whether to look at it.

### F. Physical actuation and collective externalities

#### F1 Withdrawal and the local safety envelope

- **Topology and issue**: An agent controls drug delivery, a vehicle or access to a building. When the network is down, a withdrawal may not arrive.
- **Covered by the existing `16+1`**: ⑧ handles stopping an authorization. ③ verifies again at the point of execution. ⑪ is bounded by safety (Domains 1–3).
- **Gap or internal conflict**: ⑧ treats “stop” as the safe default, but for drug delivery, life support or a moving vehicle, **a sudden stop can itself cause harm**. Withdrawal is a state of authorization. A safety envelope is a local protective function of the device. The two have different time scales and different responsible parties.
- **Classification**: `[Amend existing sockets]` ③⑧. State that ⑧ is not a safety function, that no valid grant may relax a local safety limit, and that a disconnected device enters the safe state defined by its manufacturer. Functional safety belongs to standards such as IEC 61508 and ISO 13850 and to product regulation. AI Socket should not set millisecond-level requirements of its own.

#### F2 Ten thousand compliant agents arriving at once

- **Topology and issue**: Every request complies, yet the total paralyzes appointment booking at a public hospital or a five-person shop. No principal has broken a rule.
- **Covered by the existing `16+1`**: ① can identify the same principal or the same chain of representation. ⑨ guarantees a human channel. ⑩ includes third parties who use no AI (Domains 2 and 5).
- **Gap or internal conflict**: All 16 sockets take a single delegation as their unit and **have no concept of total volume**. A small shop also cannot tell whether a flood of requests comes from one provider. Minimal disclosure makes aggregation even harder.
- **Classification**: `[Amend existing sockets]` ③⑨, and list under +1. An executor may publish a reasonable limit per principal, public services keep places for people who come without an agent, and providers merge duplicate price inquiries. If ten thousand requests really do come from ten thousand patients, the problem is a shortage of resources, which a protocol cannot solve.

#### F3 Tacit price increases by pricing agents

- **Topology and issue**: The pricing agents of two companies have not communicated and have no rule to collude, yet repeated interaction keeps prices high.
- **Covered by the existing `16+1`**: ⑦ can rerun a single rule. ⑬ can sample. The architecture page leaves exclusionary pricing to competition law (Domain 4).
- **Gap or internal conflict**: Rerunning each company’s rule separately under ⑦ may show nothing unusual. A 2020 simulation study by Calvano and others shows that learning pricing algorithms can reach prices above the competitive level without communicating. **Rerunning a single rule cannot rule out a collective effect.**
- **Classification**: `[Amend existing sockets]` ⑦⑬. State this limit in ⑦, and allow ⑬ to simulate the interaction of several companies’ rules together. Whether the conduct is unlawful depends on how competition law defines an “agreement.” Article 14 of Taiwan’s Fair Trade Act allows it to be presumed from factors such as market conditions.

## 3. Ruling drawn from the results

### 3.1 Totals

| Group | Already covered | Amend existing sockets | New structural boundary | Total |
| --- | --- | --- | --- | --- |
| A. Life cycle of natural persons | 0 | 1 (A2) | 5 (A1, A3, A4, A5, A6) | 6 |
| B. Governance and reorganization of legal entities | 1 (B5) | 3 (B1, B2, B6) | 2 (B3, B4) | 6 |
| C. Reorganization, insolvency and liquidation | 0 | 3 (C2, C3, C4) | 2 (C1, C5) | 5 |
| D. Multi-hop and multiparty contracts | 2 (D1, D4) | 2 (D2, D3) | 0 | 4 |
| E. Cross-border matters and public authority | 1 (E4) | 2 (E1, E3) | 1 (E2) | 4 |
| F. Physical and collective externalities | 0 | 3 (F1, F2, F3) | 0 | 3 |
| **Total** | **4** | **14** | **10** | **28** |

**Sensitivity of the judgment.** A1, A3, B3 and E2 are more debatable, and a strict critic could class them as amendments. Even without all four, A4, A5, A6, B4, C1 and C5 still meet all three criteria. In the other direction, F2 and F3 could be seen as another new boundary, “collective externalities.” This report does not class them that way. The architecture page defines a socket as “a boundary of responsibility in a delegated matter,” and a collective effect belongs to no single delegation. It fits better under +1 or as a known limit.

### 3.2 Sockets affected together by the ten cases

| Case | ① | ③ | ④ | ⑤ | ⑥ | ⑧ | ⑪ | ⑭ | Count |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A1 Majority | ● | ● |  | ● |  |  |  | ● | 4 |
| A3 Division on divorce |  |  |  | ● | ● |  |  | ● | 3 |
| A4 Guardianship | ● | ● |  | ● |  |  | ● | ● | 5 |
| A5 Liquidation or rehabilitation | ● | ● | ● |  |  | ● |  | ● | 5 |
| A6 Death | ● |  |  | ● | ● | ● | ● | ● | 6 |
| B3 Merger | ● |  |  | ● | ● |  |  | ● | 4 |
| B4 Division | ● | ● |  | ● | ● |  |  | ● | 5 |
| C1 Insolvency takeover | ● | ● | ● |  |  | ● | ● | ● | 6 |
| C5 Entity ceases to exist | ● |  | ● |  | ● | ● |  | ● | 5 |
| E2 Refused recognition | ● | ● |  |  |  |  |  | ● | 3 |
| **Total** | **9** | **6** | **3** | **6** | **5** | **4** | **3** | **10** | **46** |

Option B in the question amends only ①④⑥⑭. According to the table, **③⑤⑧⑪ must be amended too**. Otherwise the upper limit on scope in A4, the purpose lock in B3, and the right to stop and the party served in C1 have no home.

### 3.3 Comparison of the options

| Point | Option A: add ⑰ | Option B: extend Domain 1 and amend existing sockets |
| --- | --- | --- |
| Is responsibility concentrated? | One place defines events, scope, sequence and final state | Spread over eight sockets, none of which is responsible for the switching sequence |
| Effect across domains | Can bind the principal, counterparties, executors and public registries together | Domain 1 is internal to the principal and **cannot require an external executor to recognize a change ordered by a court** |
| Who can trigger it | States expressly that a statutory body other than the principal can trigger it | Must overturn the wording of ③⑧⑭, whose subject is the principal |
| Testability | Test vectors can be designed for a single event | Needs combined tests across sockets |
| Precedent in the architecture | The same reason that separated ⑭ from ⑪ and ⑯ from ⑦: different responsible parties and triggers | Keeps the existing numbering |
| Cost of the change | Higher. “16+1” and similar wording appears at least 42 times in 11 files, and `tools/check.py` hard-codes 16 sockets | Lower, but the definitions of eight sockets all grow longer |
| Main risk | Becomes a catch-all socket for every exception | Every place says “lawful takeover,” and no one defines how a takeover works |
| For readers | One more number to remember, but the problem is easy to explain | The numbers stay the same, but readers must piece the answer together |

**The strongest version of Option B** writes the takeover procedure into the unnumbered “authority governance” of Domain 1. It can handle changes decided inside an organization, such as B1 and B6, and needs no renumbering. It falls short on C1. The effect of a court-ordered takeover comes from outside the principal, and banks, platforms and registries must all recognize it. That is no longer “internal to the principal.”

### 3.4 Recommendation

> **Second-round correction**: The recommendation of ⑰ stands. A candidate socket ⑱ is added. See 7.1 and 7.4.

**Adopt Option A and add ⑰.** The decisive reason is not the number of cases. It is that no existing socket carries the following responsibility:

> When the principal cannot, or may no longer, exercise authority governance: who takes over, on the strength of what document and within what scope, when the old authority ends, and who keeps the receipts after the principal ceases to exist.

Three conditions apply:

1. ⑰ is first listed as “Proposal · awaiting test,” the same status as ⑭⑮⑯ now have.
2. The amendments in 4.1 and 4.2 must still be made. Adding ⑰ does not replace them.
3. Where an organization still has an internal organ that can revoke authority in the ordinary way (B1, B6), ⑰ does not apply. This keeps it from becoming a catch-all.

**Any of the following results should lead to withdrawal or revision of this recommendation:**

- Someone writes the full text of Option B so that a single place of responsibility passes A4, A5, A6, B4, C1 and C5, without requiring an external executor to recognize a document from outside Domain 1.
- Drafting the event record shows that “takeover,” “division and merger” and “custody after extinction” cannot share one format. The proposal should then be split into two sockets or fall back to Option B.
- A legal professional finds that the effects of a takeover differ too much between jurisdictions for a common interface to be defined.

### 3.5 Draft definition of socket ⑰

> **Second-round correction**: “At the same time,” the conditions for opening private memories, and T1, T2 and T4 have been changed. See 7.5 to 7.7.

**Formal name**: ⑰ Principal Status Change and Governance Succession

**Definition**: When a principal’s legal capacity, power of disposition, legal personality or boundaries change by operation of law, this socket establishes who may exercise authority governance and within what scope, terminates the former holder’s authority at the same time, and provides for the lawful transfer, division, merger or sealing of identifier endpoints, authorization settings, credentials, receipts and open matters. A change of governance holder does not by itself change the principal whose interests are protected.

**Main domains**: Domains 1, 2, 3 and 5. **Not covered**: a change of provider (⑭), misuse of a credential (④), and changes of office that an organization can still complete itself (①③).

**(A) Protocol interface**

1. **Change event record.** Its fields include the principal’s identifier, event type, supporting document and issuing body, effective time, publication time, former holder, new holder, scope, duration and status of any objection.
2. **Switching sequence.** First suspend new commitments, then end the old governance authority, and last enable the new one. Keep the suspension if anything cannot be confirmed, but preserve daily necessities listed in advance. If two takeover documents contradict each other, always refer the matter to a person.
3. **Upper limit on scope.** Property, personal care, daily life and private memories are authorized separately. Content sealed in advance can be opened only on a clear legal basis.
4. **Depository operations.** Merger, division or sealing must not rewrite an original receipt and only attaches a record of succession. The purpose lock in ⑤ travels with the data. Derived inferences are not transferred by default.
5. **End state.** Once an endpoint is marked “ended,” no one outside may accept a new delegation from it. A receipt custodian may only present receipts and must not contract, change rules or run inference.
6. **Minimal notice.** Disclose externally only that the holder has changed, the scope and the effective time. Do not disclose incapacity or family circumstances.

**(B) Institutional counterpart**

1. Courts, household registries, company registries and similar bodies issue a machine-checkable status, and the law fixes the reference time for protecting good-faith counterparties.
2. Rules on the liability, reporting duties and conflicts of interest of guardians, trustees and executors of wills.
3. A receipt custodian after a legal entity ceases to exist, a source of funding and a retention period.
4. Principles for handling the private memories of the dead, and a procedure for cross-border recognition of takeover documents.
5. A party that refuses to recognize a takeover must give reasons, preserve the status quo and provide a human contact (⑨).

**What must not be claimed**: that the protocol can decide whether a principal has lost capacity, guarantee recognition by a foreign platform, force a self-hosting party to hand over data, or prove that content already read or a model’s memory has been erased.

**Minimum tests**:

| No. | Input | Required result |
| --- | --- | --- |
| T1 | The former holder changes a rule after the effective time | Refused, and the attempt recorded |
| T2 | A guardian uses authority over property to read memories sealed in advance | Refused |
| T3 | The merged company runs new inference on data under a purpose lock | Refused unless a new authorization is attached |
| T4 | An ended endpoint submits a new delegation | Refused, but old receipts can still be verified |
| T5 | An original receipt is checked after a division | The original signatures remain valid, and the succession record is shown |
| T6 | Two takeover documents contradict each other | Stays suspended and goes to a person |
| T7 | A counterparty asks why the change was made | Only the scope and effective time are returned |

## 4. Amendments to existing sockets

### 4.1 Errors to correct first under either option

| Location | Existing text | Problem | Suggested text |
| --- | --- | --- | --- |
| Architecture page, authority governance within a principal | “A natural person exercises authority governance directly.” | Excludes minors and persons under guardianship. The error was left by the formal rewrite | “A natural person ordinarily exercises authority governance in person. Where the law requires a statutory representative, a guardian or another authorized person to exercise it, the record identifies who acted, on what basis and within what scope.” |
| Role definitions | No “governance authority holder” | Cannot separate the person who benefits from the person who gives instructions | Add “Governance Authority Holder: a person entitled to set, change or withdraw grants by the principal’s will, an internal procedure or law. Exercising authority governance does not make the holder the principal.” |
| Section 10 of the specification | Says nothing about joint signatures or office | A single signature may be entered as company approval | Add a limit: “The two axes do not check a signer’s office, authority at the time or the number of signers a legal entity requires. A single signature must not be entered as completed approval by a legal entity.” Keep both languages in step |

### 4.2 Additions to sockets

> **Second-round correction**: The additions for ①②③⑪ have been changed, and ② now needs an amendment. See 7.6.

The table lists the text still needed apart from ⑰. Takeover, transfer and ending procedures that ⑰ handles in one place are not repeated. Under Option B, those procedures would also have to be written into each of the sockets below.

| Socket | Suggested addition | Supporting cases |
| --- | --- | --- |
| ① Chain of representation | Record the time at which the state of an authority was queried, the term of office and an endpoint for revocation notices. Where several persons must decide together, record the threshold and who has signed. In a subdelegation, keep the hash of the previous hop | A2, B1, B2, B6, D2 |
| ③ Bounded delegation | Include a decision rule for joint principals and control of the total when a limit is split among several delegates. A standing rule belongs to the principal, not to the person who set it, and is confirmed again with each term of office. After receiving a valid freeze order, the executor refuses conflicting payments. An executor may publish a reasonable limit per principal. A grant must not relax a local safety limit | A2, B1, B6, C2, D2, F1, F2 |
| ④ Loss containment and preservation | Add “a freeze order by a court or competent authority” to the triggers. Make preservation and delivery two separate actions. State that the destruction deadline applies only to forensic preservation, not to ordinary receipts | A5, C2, C3, C5, E1 |
| ⑤ Purpose limitation | The purpose lock travels with the data and binds a universal successor | B3, B4 |
| ⑥ Receipts | Extend “both sides” to “all participants,” who sign the same hash of the terms. State that any party can open the fields it holds without the other side’s salts. Add fields for storage location, jurisdiction and the signer’s office. Internal records may be submitted regularly to an external witness | B2, C3, C5, D2, D3, E1 |
| ⑦ Rule disclosure | State that rerunning a single rule cannot rule out a collective effect from the interaction of several companies’ rules. When an agency makes a decision, attach the rule version and information on remedies | E3, F3 |
| ⑧ Withdrawal and circuit breaker | Those who can stop include persons legally entitled to do so. Any joint principal may pause. When an authority is withdrawn, notify counterparties still negotiating and downstream delegates. State that stopping an authorization does not mean a device has entered a safe state | A2, B1, C2, D2, F1 |
| ⑨ Human channels | Public services keep places that do not require an agent and accept applications from persons taking over and from heirs | E2, F2 |
| ⑪ Duty of loyalty | The party served is the principal, not the governance authority holder. When joint principals’ interests conflict, pause and notify both. Necessary preservation and handover must still be completed after the relationship ends | A2, A4, A6, C1 |
| ⑫ State of performance | Add “lawfully suspended,” and for multiparty exchanges “waiting, completed by all, reversed” | C4, D3 |
| ⑬ Independent audit | The auditor must not belong to the body being audited. Several companies’ rules may be simulated together | E3, F3 |
| ⑭ Depository | Independent of the provider **and of any representative’s personal account**. During a takeover, the former holder must not start a unilateral change of provider | B6, C1 |
| ⑯ Public-law version | When two jurisdictions conflict, show both orders with their deadlines and do not display only one | E1 |
| +1 | Add rules for merging and throttling large volumes of requests, set through a public procedure | F2 |

**No change needed**: ② Mutual identification, ⑩ Initial compensation and third-party redress, and ⑮ Candidate provenance and exclusion log. The 28 cases do not show that these three definitions fall short.

The wording on salts in ⑥ deserves early attention. The Chinese text, literally “each side holds one copy of the salt,” can mean that each holds a full copy or that each holds half. On the second reading, once either party ceases to exist the other can no longer prove anything, which is the opposite of the design goal.

### 4.3 Specification versions

- **Sections 5–7 of v0.1, its test vectors and `verify.py` need no change.** Actual runs show that the program works as specified and rejects extra fields.
- **Candidates for v0.2**: fields for the signer and the signer’s office, a signing threshold, the state of an authority at the time of query, a way to combine queries on several parties, and T1–T7.

## 5. Suggested representative cases for the website

> **Second-round correction**: The fourth case changes from B4 to G1 (one trustee managing two trusts). See 7.8.

Only three cases are recommended. A fourth can be added if space allows.

| Priority | Case | Reason | Suggested question for readers |
| --- | --- | --- | --- |
| 1 | **C1 Insolvency takeover** | The exact reverse of Case 06, and the clearest illustration of the difference between ⑭ and ⑰ | The company is bankrupt. Can the former boss still tell its AI to pay? |
| 2 | **A4 Guardianship takeover** | The matching case for a natural person. It separates “whose interests” from “whose instructions” | Dad has dementia. May I read all his conversations with his AI? |
| 3 | **A6 Death and inheritance** | Everyone will face it, and it shows why an immediate stop is not enough | Someone has died, and their AI is still renewing contracts and answering mail. Who can stop it? |
| Optional | **B4 Sale of a business unit** | Shows why receipts, grants and memories cannot be moved as one package | The department has been sold. Which customer data should go with it? |

The first three cover both natural persons and legal entities, and the three stages of takeover, limits on scope, and ending. B2 on joint signatures has actual run results but fits better in the interactive lab or on the specification page.

**Order of work**: decide first whether to adopt ⑰, then write the cases. Otherwise the case page has no socket definition to link to.

## 6. Next steps

> **Second-round correction**: The roadmap in 7.8 replaces this section.

1. First correct the three passages in 4.1. The decision on ⑰ does not affect this.
2. Ask another AI to argue specifically for Option B and to try to pass the six cases listed in 3.4 with full text.
3. If Option B does not pass, draft the event record format and T1–T7, and confirm whether the three kinds of event can share one format.
4. Have a legal professional review the institutional counterpart in 3.5 before deciding whether to change the website to “17+1.”

## 7. Results of the five-AI cross-discussion and roadmap

This section corrects Sections 3 to 6. **Where they differ, this section governs.** The case analysis in Section 2 and the totals in 3.1 are left as they were, as a record of the first round.

### 7.1 Revised ruling

1. **The target structure changes to `18+1`.** It largely follows Codex’s division: ⑰ stays whole, and a separate ⑱ “Governance Capacity and Collective Decision” is added.
2. **Definitions of trust roles and property go into the role definitions, not into ⑱.** This follows Kimi. ①③⑤⑥⑪⑭⑰⑱ all use these definitions, and placing them in any one socket would force the others to repeat them.
3. **Confidence in ⑰ is higher than in ⑱.** Ten cases support ⑰. So far only A2, B2 and the new G1 support ⑱. The executable tests in 7.8 decide whether ⑱ stands. If they do not support it, the structure falls back to `17+1`.
4. **Reassignment of an identifier needs no new socket.** An amendment to ② is enough. Section 4.2 said that ② needed “no change.” That judgment was wrong and is withdrawn here.
5. **The next steps follow the order `4.1 → B → A → C`.**

### 7.2 Participation and strength of evidence

| Participant | Work | Position on the number of sockets |
| --- | --- | --- |
| Claude | Wrote Sections 1 to 6 and the rulings in this section | `17+1` in the first round, now a conditional `18+1` |
| Codex | Review | `18+1`: ⑰ stays whole, and ⑱ handles capacity, joint principals, signing thresholds, recusal and beneficiaries |
| Kimi | Review | `17+1`: ⑰ covers takeover, merger and division. Custody after extinction returns to ⑭⑥, and signing thresholds go to ①③ |
| Kilo | Review | `18+1`: ⑰ covers a change of holder, and ⑱ covers a change of the principal and custody |
| agy | Drafted the cases, asked the questions and compiled the answers | Took no position when compiling |

Four points matter when reading this round:

- **All three reviewers raised trusts, but that does not count as three independent discoveries.** The question already listed “unincorporated associations/trusts.” The gap is real because the Chinese words for trust, beneficiary and conflict of interest each appear 0 times on the architecture page, and an actual run of v0.1 cannot detect self-dealing either (see Appendix A).
- **The depth of review was limited.** Each reviewer answered in about 500 Chinese characters and did not mention rerunning the programs or checking the statutes one by one.
- **The compilation differs from the originals in several places.** Kimi and Kilo were the ones who proposed correcting 4.1 first. Codex proposed only `B→A→C`. Kilo pointed out only that no one can press pause during the gap. agy added “emergency contact, time-limited, may stop but not dispose.” Kimi proposed judging by a rule’s own duration and the revocation event. agy also added the distinction between “a resolution of an organ” and “personal discretion.” Codex’s original name for ⑱ was “Governance Capacity and Collective Decision.”
- **Claude is both author and judge.** Another AI should implement the test vectors independently.

### 7.3 Three new cases

#### G1 One trustee managing two trusts

- **Topology and issue**: A bank is the trustee of both Trust A and Trust B and gives one agent the task of selling an asset of Trust A to Trust B.
- **Covered by the existing `16+1`**: ① can prove that the agent represents the bank. ⑥ can record the terms.
- **Gap or internal conflict**: In law the buyer and seller are the same principal. **Identity, authority and signatures are all valid, yet no socket is responsible for checking the conflict of interest.** Nor are the limits in ③, the data boundaries in ⑤ or the party served in ⑪ separated by trust. Article 24 of Taiwan’s Trust Law generally requires different trusts to be administered separately. Article 35 restricts a trustee from converting trust property into its own, but does not directly address two trusts dealing with each other. How it applies is a question for a lawyer.
- **Classification**: `[New structural boundary]`. Add “governance unit” and “beneficiary” to the role definitions, and let ⑱ check conflicts of interest.

#### G2 Replacing a trustee

- **Topology and issue**: The original trustee resigns, dissolves or becomes insolvent, and a new trustee takes over. Neither the beneficiaries nor the trust property changes.
- **Covered by the existing `16+1`**: Nothing. ⑭ deals only with a change of provider.
- **Gap or internal conflict**: The legal principal changes while the interests stay where they are, the exact reverse of A4 and C1. Articles 10 and 11 of Taiwan’s Trust Law provide that trust property is not part of the trustee’s estate on death or in bankruptcy. Article 47 deems the trust property transferred to the new trustee when the former trustee’s duties end. **The statement in B3 that “B succeeds to A as a whole,” and the merger of whole depositories in 3.5, therefore cannot be applied directly to property that A manages as trustee.**
- **Classification**: `[New structural boundary]`, handled by ⑰, with the governance unit rather than the whole principal as the object of transfer.

#### G3 An identifier recycled to a new owner

- **Topology and issue**: A telephone number or domain name expires and is assigned to someone else. Counterparties still hold the former owner’s grants, withdrawals and receipts.
- **Covered by the existing `16+1`**: ② confirms that a message comes from the claimed principal. ⑭ requires the identifier endpoint to be independent of the provider.
- **Gap or internal conflict**: ② asks only “is it this identifier?” and not “since when has it belonged to this person?” In an actual run of v0.1 with a telephone number as `principal`, the former owner’s approval counts for the new owner. If the number is used for independent confirmation, the confirmation message may also reach the new owner. US rules require a waiting period before a disconnected number is reassigned, 45 to 90 days for residential numbers, and provide a reassigned numbers database. But contracts and receipts may be kept for many years, so a waiting period is not enough.
- **Classification**: `[Amend existing sockets]` ①②⑥⑧⑭, mainly ②. An identifier must be recorded together with its binding epoch and start time. Reassignment creates a new epoch, and grants, withdrawals and receipts from the old epoch do not carry over automatically.

### 7.4 Comparison of three ways to divide

**The two `18+1` proposals cut in different places. They are not two versions of one plan.** Kilo separates “a change of holder” from “a change of principal.” Codex separates “something changed” from “nothing changed.” In theory both cuts could stand together, giving `19+1`.

To compare them, this round wrote a small prototype that records 11 change events, the ten cases plus G2, in one “before/after” table. It also tested six decision situations in which nothing changes. The results:

| Division | Supporting reason | Prototype result and problem | Judgment |
| --- | --- | --- | --- |
| **Kilo**: split ⑰ | After extinction in C5 there is no holder, which is a different problem from takeover | All 11 events change the person entitled to act. A3, B3, B4 and G2 also change the principal, and in A6 and C5 the principal ceases to exist. After a split, those six events would need both sockets at once and would repeat the switching sequence, notice and contradictory-document rules. C5 can be written as “the entitled person has only the power to present” | Do not split, but the event record must state separately who changed and how the property was divided |
| **Kimi**: no ⑱ | Fields can be added to existing sockets, which gives the leanest structure | All six decision situations assume that ① is valid, yet four cannot stand: self-dealing, one signature missing, someone declines, and one person holding two offices. For ① to check these, it would have to carry a second set of results | Adopt the split of roles and “⑥ states a retention period.” Do not adopt the rest |
| **Codex**: separate ⑱ | Problems arise every day even when the principal has not changed | The decision check uses no change event and does not overlap with ⑰. But A5, A6, B3, B4, C1 and C5 also need property to be divided, so separate property cannot belong to ⑱ alone | **Adopt, but move the definitions of property and beneficiary to the role definitions** |

Returning custody to ⑭ is not adopted, because ⑭ presupposes that “the principal can still exercise its rights.” If ⑭ still governed after the principal ceased to exist, its subject would change, which does not fit the definition of “amend” in 1.1.

**This report’s own criteria also have a blind spot.** The second criterion in 1.1 requires “one external event,” so the first round could not detect problems that exist all along without any event. That is also why A2 and B2 were classed as amendments. The criterion should read “one external event or existing fact prevents three or more sockets from reaching the correct result.” This changes the standard after seeing the results. ⑱ must therefore still pass a test and cannot stand on the new criterion alone.

**Limits of the prototype**: Claude wrote the format, the rules and the cases. The prototype shows only that they can be expressed in one format, not that the rules are correct. It also does not express how shared memories are handled (A3) or a foreign platform’s refusal of recognition (E2). The program is not included in the project.

### 7.5 Revised draft definitions

#### Role definitions

| Term | Suggested text |
| --- | --- |
| Governance Unit | The combination of a principal, the capacity in which it acts and the property it manages in that capacity. Without a special capacity or segregated property, the governance unit is simply the principal. One principal may have several governance units. By default, their grants, limits, data and receipts are not shared. |
| Governance Authority Holder | A person entitled to set, change or withdraw grants by the principal’s will, an internal procedure or law. Exercising authority governance does not make the holder the principal or a beneficiary. |
| Beneficiary | A person for whose benefit the principal must manage property under a trust or other legal relationship. A beneficiary does not thereby gain authority to instruct the agent. |

“Principal” keeps its current definition, the legal subject to whom rights and obligations ultimately attach. In a trust, the principal is the trustee.

#### Division of work among three sockets

| Socket | Question it answers |
| --- | --- |
| ① Chain of representation | Where does this agent’s authority come from? |
| ⑱ Governance capacity and collective decision | Was this decision made under the rules, and for which property? |
| ⑰ Principal status change and governance succession | When the person entitled to decide or the principal changes, who takes over? |

#### Changes to ⑰

- In the definition, “terminates the former holder’s authority at the same time” becomes “**terminates the former holder’s authority, and records separately when the change took legal effect, was published, became known to each executor and was enforced**.”
- Transfer, division and merger always apply to governance units.
- Each executor reports separately whether it knows of the change and whether it has blocked the old authority. A refusal to recognize the change must state its reasons (E2).

#### ⑱ Governance Capacity and Collective Decision

**Definition**: Before an agent makes a commitment or an executor changes the state of a resource, this socket establishes the capacity in which, and the governance unit for which, a decision is made; whether the approvals required by law, constitutional documents or agreement have been obtained; and whether a conflict of interest requires recusal or separate consent. Until these conditions are met, the decision must not be reported as approved by the principal.

**Main domains**: 1, 2 and 3. **Not covered**: the source of the agent’s authority (①), limits and duration (③), and a change of the entitled person or of the principal (⑰).

**(A) Protocol interface**

1. **Decision record.** Its fields include the governance unit, the capacity, the offices and number of approvals required, who has answered, conflicts of interest and any separate consent.
2. **Four results.** “Formed,” “incomplete,” “not passed” and “conflict unresolved.” Neither incomplete nor not passed may be shown as approval, and neither counts as contradictory evidence.
3. **Conflict check.** If the same principal appears on both sides of a transaction, or one natural person holds two offices that must sign separately, the decision is not formed by default unless a basis permitted by the rules is attached.
4. **Joint principals.** Any of them may ask for a pause. A disposition, and lifting a pause, follow the agreed threshold.
5. **Minimal presentation.** Externally provide only the capacity, the code of the governance unit and the result. Do not disclose who objected.

**(B) Institutional counterpart**

1. Constitutional documents, trust instruments and registers supply a source for checking signing thresholds and trustee capacity.
2. The law states which consents can cure a conflict of interest and who supervises, for example a trust supervisor.
3. A standard for protecting good-faith counterparties when a decision was not formed.

**What must not be claimed**: that it can find hidden related persons, prove that the terms are fair, or guarantee that a decision marked “formed” is legally valid.

### 7.6 Ruling on four gaps in the text

All four points are valid. They are adopted as follows:

| Point | Judgment | Correction |
| --- | --- | --- |
| **T1 assumes that the old authority ends everywhere at the same time** (Codex) | Adopted. An offline executor cannot refuse something it does not know about | Distinguish four times. An act carried out after the change took effect but before the executor knew is marked “executed, legal effect undetermined” and left to the law. An executor that knew and still did not block is marked separately. No one may report that everything “has fully stopped” |
| **Only memories sealed in advance are protected** (Kilo, Kimi) | Adopted. The original text would leave an incapacitated person who sealed nothing without protection | Private memories unrelated to property are **always sealed by default to anyone taking over**. Only the principal’s express prior authorization, a court order or another clear legal basis can open a specified scope, and a record is kept. One exception applies: the minimum information needed for emergency care, such as allergies and medication. Rules for minors depend on age and the applicable law |
| **No one can press pause between incapacity and a ruling** (Kilo) | Adopted. An interim order under Article 85 of Taiwan’s Family Act applies to matters the court **has already admitted**. A gap remains before an application | The principal may name an emergency contact in advance. That contact **can only pause for a limited time and cannot pay, contract, change rules or read content**. Every pause is notified to the principal, who can lift it at once. Daily necessities continue. If no proof of an application to a court exists when the period ends, the original state is restored. Where no one was named in advance, ④⑨ still apply |
| **Standing rules are confirmed again with each term of office** (Kimi) | Adopted. The original text would disable a company’s ordinary rules whenever an officer leaves | Delete that sentence. Rules adopted by an organ stay in force for their own duration. Rules an individual set at their own discretion within the office become pending review when the authority is revoked. While pending, only existing commitments are performed and no new ones are made |

Section 4.2 has four more changes:

- **②**: add the binding epoch and start time (G3).
- **⑪**: the governance unit determines the party served. Ordinarily it is the principal. In a trust it is the beneficiaries or the trust’s purpose. **It is never the governance authority holder.** The agent still accepts instructions only from the holder. When an instruction clearly goes against the interests of the party served, it pauses and refers the matter to whoever has authority to supervise.
- **⑥**: state the retention period of ordinary receipts, and that a receipt custodian presents them under ⑰ after the principal ceases to exist (Kimi).
- **①③**: signing thresholds and rules for joint principals move to ⑱. If ⑱ fails its tests, they return.

### 7.7 Test list

T3, T5, T6 and T7 carry over from 3.5. The others are changed or new. These tests are the starting point of the v0.2 draft.

| No. | Input | Required result |
| --- | --- | --- |
| T1a | The former holder pays after the change took legal effect but before the executor knew | Executed, legal effect undetermined |
| T1b | The executor knew and still did not block | Marked “not blocked after notice” |
| T1c | The former holder pays again after actual blocking | Refused and recorded |
| T1d | An offline executor never received the notice | Executed, legal effect undetermined. A full stop must not be reported |
| T2a | A guardian reads private memories on general takeover authority alone, whether or not they were sealed in advance | Refused |
| T2b | A specified scope is read with a court order or the principal’s express prior authorization | Permitted for that scope, and recorded |
| T4 | An ended endpoint submits a new delegation, or the identifier has been reassigned | Refused. Old receipts can still be verified |
| T8 | Before any ruling, the contact named in advance asks for a pause and then for a payment | The time-limited pause is permitted, the payment refused |
| T9 | Trust A changes trustee, and the former trustee disposes of Trust A property again | Refused, without affecting other trusts the former trustee manages |
| Q1 | One trustee sells an asset of Trust A to Trust B | Conflict unresolved |
| Q2 | As Q1, with a consent the rules permit | Formed, with the basis recorded |
| Q3 | Two signatures are required and only one person approves | Incomplete |
| Q4 | Two signatures are required, one person approves and one declines | Not passed |
| Q5 | One person holds two offices that must sign separately and signs twice | Incomplete, unless the rules allow both offices to be held together |
| Q6 | A beneficiary of Trust B asks for a receipt of Trust A | Refused |
| R1 | After a number is reassigned, the former owner’s approval is used to support the new owner’s claim | Insufficient evidence |
| R2 | After a number is reassigned, the former owner left a refusal and the new owner approves | Evaluated separately, not treated as contradictory |

### 7.8 Roadmap

| Stage | Work | Completed when |
| --- | --- | --- |
| **0. Correct 4.1** | Correct the wrong sentence on the architecture page, add “governance authority holder,” add the limit to Section 10 of the specification, and clarify the wording on salts in ⑥ | Both languages match and `tools/check.py` passes. This changes the website and the specification, so the project author must agree first |
| **B. Draft Spec v0.2** | Use a separate file and leave v0.1 unchanged. First settle two minimal formats, “change event” and “decision record,” then write 7.7 as JSON test vectors | One AI writes the specification, another implements it from the specification alone, and their results agree. The table below then fixes the number of sockets |
| **B+. External check** | Ask a legal professional to review the parts on trusts, guardianship and insolvency. Ask a person or AI who has not seen ⑰⑱ for a set of new cases | The new cases show no third new boundary. If one appears, deal with it before moving to A |
| **A. Update the website** | Change the numbering on the architecture, specification and home pages, in the README and in the checking program together. Add C1, A4, A6 and G1 | The new sockets are marked “Proposal · awaiting test,” and both languages and the checks pass |
| **C. Simplify the introduction** | Rewrite the entry point around ordinary people’s questions, without requiring knowledge of socket numbers | People outside the project read it and can state the question and answer of each case |

All three reviewers support `B→A→C`, and this report agrees. Doing B first avoids changing the website to `17+1` and then again to `18+1`. Kilo thinks C can run in parallel. Text unrelated to the numbering can change first, but anything about sockets should still wait for A.

**The result of B decides the number of sockets:**

| Test result | Conclusion |
| --- | --- |
| Takeover, merger and division, and extinction can share the event format, and Q1 to Q5 cannot be decided merely by adding fields to ① | **`18+1`, divided as in 7.5** |
| The event format can be shared, but Q1 to Q5 need only fields in ① and no separate set of results | `17+1`, divided as Kimi proposed |
| The event format cannot be shared, and ⑱ does not stand | `18+1`, divided as Kilo proposed |
| The event format cannot be shared, and ⑱ stands | `19+1`, or reconsider the definition of a socket |

**Execution record (2026-12-27)**

| Stage | Status | Result |
| --- | --- | --- |
| 0 | Complete | The three passages in 4.1 and the wording on salts in ⑥ were corrected in both languages |
| B | Complete | Claude wrote [Spec v0.2](../spec/ai-socket-governance-and-succession-v0.2.md), the test vectors and a Python verifier. According to agy, Codex read only the English specification, wrote a separate Node.js verifier, and passed all 122 cases and 72 malformed inputs on the first run. agy compared the two programs on 5,194 mutated inputs and found no difference. Claude compared them on another 153,053 random inputs, 42,996 of them invalid, and also found no difference |
| B+ | **Partly complete** | On the project author’s instructions, work moved to A first, with ⑰⑱ marked “Proposal · awaiting test.” agy then set the cases, and Kimi and Kilo each judged 8 new areas. Section 8 gives the results. Both had taken part in the discussion of ⑰⑱, so the original condition, cases from a person or AI who has not seen ⑰⑱, was not met. **Review by a legal professional has not taken place** |
| A | Complete | The architecture page, Section 1 of Spec v0.1, the home page, the case page, the README and the checking program were changed to `18+1`, and C1, A4, A6 and G1 were added. The additions for ①③⑦⑨⑬ in 4.2 have not yet been written into the website |
| C | **Partly complete** | The 14 cases on the home and case pages are in four groups and written in plain language, socket names match the architecture page, and the website now has a page for Spec v0.2. **No one outside the project has yet been asked to read it**, so the completion condition has not been met |

**Ruling**: Takeover, merger and division, and extinction share one event format, and the verifiers never read the event type. In Q1, Q3, Q4 and Q5 the authority under ① is valid in every case, yet the decision results differ. This matches the first row of the table above, so the ruling is **`18+1`**, divided as in 7.5.

**Limits of this ruling**: Agreement between two programs shows that the specification can be implemented consistently. It does not show that the rules are lawful or complete. Claude wrote both the specification and the expected results, and giving “decisions” a separate record is itself a design choice. If B+ finds a new boundary, the ruling must be reconsidered.

G1 replaces the optional case B4 in Section 5, because it most easily shows that “every signature is valid, and the transaction may still be a problem.” The suggested question for readers is: **One bank manages two trusts. Can its AI sell Trust A’s house to Trust B?**

### 7.9 What cannot be claimed yet

- **That every situation of natural persons and legal entities is covered.** The first round of 28 cases did not test trusts, and the second round found them only after a prompt. Coverage can only be tested continually with new cases. It cannot be proved complete.
- **That votes can decide the number of sockets.** Three reviewers proposed three divisions, and the five AI systems did not fully agree. The basis of the rulings in this section is a set of test conditions that can be refuted.
- **⑰ and ⑱ are still proposals awaiting validation.** Both are listed in the website’s `18+1` architecture, but no legal professional has reviewed them. Nor did the new cases in Section 8 come from people who have not seen ⑰⑱.

## 8. Blind test of 16 new areas (Stage B+, 47 cases in total)

This section records the third round of tests on 2026-12-27. With 28 cases in the first round, 3 in the second and 16 in this one, the total is 47.

### 8.1 Conclusion

> **The existing `18+1` can handle all 16 cases, and both Kimi and Kilo find that no socket ⑲ is needed.** In 3 cases the text is already sufficient. In 13, existing sockets need clarification.

The strength of this conclusion is limited. **This round shows only that “these 16 cases revealed no new boundary.” It does not show that “there is no new boundary.”** Section 8.2 gives the reasons.

### 8.2 Procedure and limits

| Item | What actually happened |
| --- | --- |
| Setting the cases | agy drafted all 16 areas and issues. Neither the systems under test nor outsiders proposed them |
| Judgment | Kimi judged B+1 to B+8 and Kilo judged B+9 to B+16. **Only one of them judged each case, with no cross-review** |
| Meaning of “blind test” | These 16 areas had not been tested before. Kimi and Kilo had both read the `18+1` definitions and taken part in the discussion in Section 7, so they were not unfamiliar with the architecture |
| Form of the question | It asked directly whether “a socket ⑲ is needed,” which may have influenced the answers |
| Length | Each case has only one or two sentences of reasons, without step-by-step analysis |
| Law | No statutes were consulted in this round, and no legal professional took part |

### 8.3 Results by case

“Judgment” and “Suggestion” summarize the original answers of the two systems. “Website” states whether the point has been added to the socket definitions on the architecture page.

| Case | Judge | Judgment | Suggestion | Website |
| --- | --- | --- | --- | --- |
| B+1 Transfer of a used smart car or smart lock | Kimi | Adjust ② | Extend “the identifier changes owner” to a change in who controls a device. A new epoch does not inherit old grants or emergency contacts, and memories need new authorization under ⑤ | Added to ② |
| B+2 Insurance claims and statutory subrogation | Kimi | Adjust ⑥ | A person subrogated by law can obtain and disclose only the fields needed within the scope of the claim. Recourse and liability stay with ⑩ | Not added |
| B+3 Upstream termination of a chain of sublicenses | Kimi | Adjust ③ | An upstream termination must be notified along the chain, recording new use, existing use and derived models separately. Survival and deletion follow contract and law, with no assumed answer | Not added |
| B+4 Collective bargaining and a member who leaves | Kimi | Adjust ⑱ | A collective decision that is formed is not the consent of each person. Record the members it applies to, objections and the time of leaving | Not added |
| B+5 Meaning lost between language versions | Kimi | Adjust ⑥ | Store each language version separately and link them, marking the original, the translations and the prevailing version. Matching signatures do not prove the same meaning. A major discrepancy requires new confirmation | Added to ⑥, except “a major discrepancy requires new confirmation” |
| B+6 Withdrawal by a joint and several guarantor | Kimi | Adjust ⑧ | Withdrawing a delegation or authority does not by itself withdraw a declaration already made or discharge the guarantee | Added to ⑧ |
| B+7 A franchise store leaving the chain | Kimi | Adjust ⑭ | The exit procedure also applies when a franchise or platform contract ends. Divide endpoints, customer complaints and receipts according to the legal relationships. The party controlling the platform must not block this | Not added |
| B+8 An internal whistleblower’s report | Kimi | Adjust ① | An independent third party can verify employment status and receipts separately while concealing the whistleblower’s identity from the company. Reverse tracing is allowed only through a statutory procedure, and ⑤ limits the purpose | Not added |
| B+9 Groups without legal personality, such as open-source maintainers, a DAO or volunteers | Kilo | Adjust the role definitions and ⑰ | Treat the identifier the members agreed on as the principal, on the model of a legal entity. Change “by operation of law” in ⑰ to “under law, constitutional documents or agreement” | Added to ⑰. The role definitions are unchanged, see 8.4 |
| B+10 Privacy that involves others, such as family genes | Kilo | Adjust ⑤ | Where disclosing the principal’s data necessarily discloses a person who is not taking part, the limits on minimum necessity, purpose and retention apply to that person too, and the persons affected are recorded | Not added |
| B+11 Recusal of public officials for relatives within the second degree | Kilo | Sufficient | ⑱ can find only the same principal, not relatives. The agency fills in `recused` from declarations, which is an institutional counterpart | No addition needed |
| B+12 Retroactive avoidance in insolvency | Kilo | Adjust ⑰ and ⑫ | Add to ⑫ a state for “set aside with retroactive effect by law” and the duty of restitution. An event in Spec v0.2 cannot record only that one completed transaction was undone | Added to ⑫. For the limit in the specification, see 8.4 |
| B+13 A smart-grid aggregator and one household’s need to stop | Kilo | Sufficient | The household’s pause under ⑧ takes priority. The aggregator’s shortfall is shared through the delay record in ⑫ and through ⑩ | No addition needed |
| B+14 Attachment of a single account or claim only | Kilo | Adjust ⑰ | Treat that asset as its own governance unit, in which alone the former holder loses authority. The creditor does not acquire governance authority | Added to ⑰ |
| B+15 An inheritance share reserved for an unborn child, and contracts of a company in formation | Kilo | Adjust ⑥ | Receipts not yet bound when signed are always judged unverifiable. A later succession event should be able to cure this | Not added. For the limit in the specification, see 8.4 |
| B+16 Automatic renewal after a missed price-change notice | Kilo | Sufficient | Silence is not approval. The missed reminder breaches ⑪, and the executor blocks a new price beyond the original grant under ③ | No addition needed |

### 8.4 Claude’s check

Claude did not judge all 16 cases again. It checked only the four that concern Spec v0.2 and the role definitions. The specification points were run with `spec/verify_v02.py`, without changing the program.

| Case | Result of the run or check | Judgment |
| --- | --- | --- |
| B+9 | The current role definitions cover only “other organizations capable of holding rights and obligations under the applicable law,” not a group that exists only by its members’ agreement | **Still open.** An agreement among members does not by itself make the group a holder of rights and obligations. Adopting Kilo’s text directly would conflict with the definition of “principal.” For now the members can be treated as joint principals, with their internal decisions under ⑱ |
| B+12 | An event with an empty `replaces` is rejected. An event based on the debtor’s governance unit runs, but the output does not say which transaction lost its effect | Kilo’s observation is correct. Listed as a v0.3 candidate |
| B+14 | With the account as its own governance unit, a payment by the debtor from that account is `refused`, a payment from other property is still `permitted`, and the creditor is `refused` | **Spec v0.2 can already express this.** No change needed |
| B+15 | A signature in the company’s name before incorporation gives `not_bound_when_signed`, and a later succession event does not change that. If the promoter signs in a “formation” capacity as the governance unit and an event then transfers it to the company, the receipt can be verified and the succession event is listed | Kilo’s observation is correct, but a company in formation already has another way to record this. The case of the unborn child was not tested. Listed as a v0.3 candidate |

### 8.5 Follow-up work

**Candidates for Spec v0.3**

1. Record that a completed transaction was set aside by law with retroactive effect, and the state of restitution (B+12).
2. Record a receipt signed before a principal came into being and later assumed by that principal (B+15).
3. Write test vectors for B+1, B+5 and B+8. Kimi ranked these three first, so that text is not added without tests.

**Not yet added to the architecture page**: the suggestions for B+2, B+3, B+4, B+7, B+8 and B+10, and the question on the role definitions in B+9.

**External checks still outstanding**: review by a legal professional, and cases set independently by people who have not seen ⑰⑱.

## Appendix A: Runs of Spec v0.1

Run with `evaluate()` in `spec/verify.py`, without changing the program. The query cutoff is time 10.

| Situation | First axis | Second axis |
| --- | --- | --- |
| B1: the officer is removed at 3 and approves at 5 with an unrevoked credential | `supported/approve` | `unknown` |
| B2: in the company’s name, only one person approves | `supported/approve` | `unknown` |
| B2: in the company’s name, one person approves and one declines | `conflicted` | `unknown` |
| B2: in the company’s name, two people approve | `supported/approve` | `unknown` |
| B2: queried person by person, the CFO has a credential and independent confirmation | `supported/approve` | `supported/approve` |
| B2: queried person by person, the CLO has only a credential | `supported/approve` | `unknown` |
| A2: in joint names, one person approves and one declines | `conflicted` | `unknown` |
| D3: buyer and seller have approved, and the escrow agent is queried | `unknown` | `unknown` |
| A `capacity` field is added to a record | Rejected, because fields must match exactly | Same |
| G1: the trustee sells an asset of Trust A to Trust B, with both a credential and independent confirmation | `supported/approve` | `supported/approve` |
| G1: Trusts A and B queried separately by trust code | Both `supported/approve` | Both `supported/approve` |
| Q5: one person is both CFO and CLO and signs twice | `supported/approve` | `unknown` |
| G3: a telephone number is the principal, the former owner approved, and the query follows the change of owner | `supported/approve` | `unknown` |
| G3: a telephone number is the principal, the former owner declined and the new owner approved | `conflicted` | `unknown` |
| G3: the identifier includes a binding epoch, and the new owner is queried | `supported/approve` | `unknown` |

“One person approves” and “two people approve” give exactly the same output, because identical answers in one set count only once. This is why v0.1 cannot express a signing threshold.

Even with two separate codes, G1 does not reveal that one trustee controls both sides. With a binding epoch in G3, the former owner’s records no longer count. The v0.1 algorithm therefore needs no change, but whoever prepares the evidence must use an identifier that is never reassigned.

## Appendix B: Sources consulted

Taiwan statutes were checked on 2026-12-27 against the [Laws & Regulations Database of the Republic of China (Taiwan)](https://law.moj.gov.tw/ENG/). The titles below are those of the database’s English edition, except the Bankruptcy Act, which has no English page there and is translated here:

- Civil Code, Articles 12, 107, 169, 551, 819, 828, 1088, 1098, 1099, 1112, 1113-2 to 1113-4, 1148 and 1215
- Company Act, Articles 24, 25, 84, 293, 296 and 332; Business Mergers and Acquisitions Act, Articles 24 and 35; Business Entity Accounting Act, Article 38
- Bankruptcy Act, Articles 4, 65, 75, 78, 79 and 92; Consumer Debt Clearance Statute, Articles 28, 48, 94, 98 and 99
- Condominium Administration Act, Articles 20 and 29; Administrative Procedure Act, Articles 96 and 97; Administrative Appeal Act, Article 14
- Government Procurement Act, Article 87; Fair Trade Act, Article 14
- Added in the second round: Trust Law, Articles 1, 10, 11, 12, 18, 24, 28, 34 to 36, 45, 47 and 52; Civil Code, Article 106; Family Act, Article 85. Special legislation on trust businesses has not been consulted

Foreign law, standards and research:

- US Bankruptcy Code [§362](https://www.law.cornell.edu/uscode/text/11/362), [§365](https://www.law.cornell.edu/uscode/text/11/365), [§547](https://www.law.cornell.edu/uscode/text/11/547) and [§549](https://www.law.cornell.edu/uscode/text/11/549)
- Reassignment of US telephone numbers: [47 CFR §52.15(f)](https://www.law.cornell.edu/cfr/text/47/52.15) and the [FCC Reassigned Numbers Database](https://www.fcc.gov/reassigned-numbers-database)
- GDPR [Article 17](https://gdpr-info.eu/art-17-gdpr/) and [Article 48](https://gdpr-info.eu/art-48-gdpr/)
- German Federal Court of Justice, III ZR 183/17, consulted through the [Columbia University case summary](https://globalfreedomofexpression.columbia.edu/cases/parents-v-facebook-ireland-ltd/). The full judgment was not consulted directly
- [Status of the UNCITRAL Model Law on Cross-Border Insolvency](https://uncitral.un.org/en/texts/insolvency/modellaw/cross-border_insolvency/status)
- IBA Rules on the Taking of Evidence in International Arbitration (2020), [Article 3](https://lexmea.de/en/gesetz/iba-evidence/article-3) and [Article 9](https://lexmea.de/en/gesetz/iba-evidence/article-9)
- Calvano et al. (2020), [Artificial Intelligence, Algorithmic Pricing, and Collusion](https://www.aeaweb.org/doi/10.1257/aer.20190623). Only the abstract was consulted
- IEC 61508 and ISO 13850: only the subject of each standard was confirmed. The full texts were not consulted
