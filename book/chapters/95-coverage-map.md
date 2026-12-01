# Coverage Map

**Summary:** *Every skill on the published blueprint and the chapter that owns it. Use this
to find the chapter behind a weakness rather than reading in order. One thing changed on 7
December 2026 and it changes how this map can be used: the blueprint now publishes a weight
per **domain** only, where the previous edition published one per skill. Weights below are
therefore domain weights, and any per-skill percentage you meet in older preparation
material has been withdrawn rather than revised.*

## What Changed on 7 December 2026, and Why This Map Was Rebuilt

The exam guide effective 7 December 2026 revised the objectives, the descriptions and the
sample items.<sup>[1]</sup> Three changes matter more than the rest.

**The weights moved, and some of them moved a long way.** Applications and Integration fell
from 33.1% to 20%. Eval, Testing, and Debugging rose from 2.6% to 10%, and Claude Code from
3.1% to 8%. A study plan built on the previous edition's spread puts the evenings in the
wrong place.

**Weights are now per domain only.** The previous edition gave a percentage for each of its
25 skills. The current one gives eight domain percentages and no skill percentages at all.
This map prints what the blueprint prints.

**Four skills were deleted, three added, and the rest rewritten.** The deleted ones are
Understanding Requirements, Systems Life Cycle, Software Engineering Foundations and
Technical Fundamentals, which were the exclusive property of Chapters 15, 23, 17 and 2.
**Their subject matter did not leave the exam**; it was folded into the surviving skills,
which is why those four chapters are listed below as supporting skills they no longer
exclusively own. A blueprint that stops naming REST semantics as a skill has not stopped
asking about idempotent retries.

Two skills on the current blueprint are new ground, and this edition of the book added a
chapter for each: **Claude Code Customization and Extension** (Chapter 24) and **Grounding
and Source Citation** (Chapter 25).

## Domain 1: Agents and Workflows (17%)

| Skill | Owned by | Also supported by |
|---|---|---|
| **1.1** Architecture and Runtime Selection | Chapter 12, *Known Steps Take a Chain; Unknown Ones an Agent* | Chapter 15, *The Constraints Nobody States Decide the Design*; Chapter 13 |
| **1.2** Agent SDK Construction and Hooks | Chapter 13, *The Loop, the Harness, and What You Stop Owning* | Chapter 21, *A Rule in a Prompt Is Not Enforcement* |
| **1.3** Agent Pattern Diagnosis | Chapter 12, *Known Steps Take a Chain; Unknown Ones an Agent* | Chapter 19, *A Test Says It Broke; a Trace Says Where* |

## Domain 2: Applications and Integration (20%)

| Skill | Owned by | Also supported by |
|---|---|---|
| **2.1** Messages API Mechanics | Chapter 3, *Messages, Streaming, Batches: Who Is Waiting Decides* | — |
| **2.2** Application Boundary and Surface Behavior | Chapter 16, *Boundaries, Sessions, and Where Instructions Land* | — |
| **2.3** Configuration and SDLC Integration | Chapter 18, *An Unpinned Version Is an Untracked Change* | Chapter 17, *REST, Versioning, Review: the Exam Beyond Claude*; Chapter 23, *Deploy Is a Phase Boundary, Not the End* |
| **2.4** Integration Resilience | Chapter 2, *Four Parts to Every Call, and Three Places It Breaks* | Chapter 3 (streaming terminal events, Files API ingestion); Chapter 17 |

## Domain 3: Claude Code (8%)

| Skill | Owned by | Also supported by |
|---|---|---|
| **3.1** Claude Code Operation | Chapter 14, *Permission Modes and Where the Human Gate Goes* | — |
| **3.2** Claude Code Customization and Extension | Chapter 24, *Six Names, Fewer Mechanisms, One Packaging Decision* | Chapter 11, *Four Mechanisms, Decided by What Must Execute* |

## Domain 4: Eval, Testing, and Debugging (10%)

| Skill | Owned by | Also supported by |
|---|---|---|
| **4.1** Evaluation Design | Chapter 19, *A Test Says It Broke; a Trace Says Where* | Chapter 4, *A Model Choice Is Three Numbers You Were Not Given* (release regression) |
| **4.2** Failure-Mode Diagnosis | Chapter 19, *A Test Says It Broke; a Trace Says Where* | Chapter 2 (integration seam); Chapter 12 (agent patterns) |

## Domain 5: Model Selection and Optimization (12%)

| Skill | Owned by | Also supported by |
|---|---|---|
| **5.1** Generation Mechanics and Model Options | Chapter 1, *What This Exam Tests That an Interview Does Not* | — |
| **5.2** Model Tier Selection and Release Planning | Chapter 4, *A Model Choice Is Three Numbers You Were Not Given* | Chapter 19 (the regression suite that makes a release safe) |
| **5.3** Cost Diagnosis and Optimization | Chapter 8, *Cost Follows What You Resend, Not What You Ask* | — |

## Domain 6: Prompt and Context Engineering (15%)

| Skill | Owned by | Also supported by |
|---|---|---|
| **6.1** Context Management for Long-Running Sessions | Chapter 7, *The Window Is a Budget, and Everything Competes* | — |
| **6.2** Prompt Revision | Chapter 5, *Instruction Placement Is a Trust Decision* | Chapter 19 (the evaluation that exposed the gap) |
| **6.3** Structured Output and Defensive Parsing | Chapter 6, *Schema-Valid Is Not the Same as Correct* | — |
| **6.4** Grounding and Source Citation | Chapter 25, *Answer From the Documents, or Say You Cannot* | Chapter 7 (what fits in the window); Chapter 8 (what it costs to resend) |

## Domain 7: Security and Safety (8%)

| Skill | Owned by | Also supported by |
|---|---|---|
| **7.1** Prompt Injection and Jailbreak Defense | Chapter 20, *The Attack Arrives as Content You Asked For* | — |
| **7.2** Deterministic Guardrails and Least Privilege | Chapter 21, *A Rule in a Prompt Is Not Enforcement* | Chapter 14 (permission modes and deny rules) |
| **7.3** API Key and Credential Handling | Chapter 22, *One Credential: What It Reaches, and for How Long* | — |

## Domain 8: Tools and MCP (10%)

| Skill | Owned by | Also supported by |
|---|---|---|
| **8.1** Tool Design and Response Shaping | Chapter 9, *The Description Is the Input, Not the Documentation* | — |
| **8.2** MCP Server Development and Integration | Chapter 10, *One Server, Many Clients, Transport by Locality* | — |
| **8.3** Capability Mechanism Selection | Chapter 11, *Four Mechanisms, Decided by What Must Execute* | Chapter 24 (the same decision inside Claude Code) |

## Where the Weight Is

Reading order follows the order you meet the decisions, not the blueprint, so a domain is
spread across the book rather than gathered into one place. If you are rationing time, these
are the numbers that should drive it.

| Domain | Weight | Chapters covering it |
|---|---|---|
| 1 Agents and Workflows | **17%** | 12, 13, 15 |
| 2 Applications and Integration | **20%** | 2, 3, 16, 17, 18, 23 |
| 3 Claude Code | **8%** | 14, 24 |
| 4 Eval, Testing, and Debugging | **10%** | 19 |
| 5 Model Selection and Optimization | **12%** | 1, 4, 8 |
| 6 Prompt and Context Engineering | **15%** | 5, 6, 7, 25 |
| 7 Security and Safety | **8%** | 20, 21, 22 |
| 8 Tools and MCP | **10%** | 9, 10, 11 |

The spread is **two and a half to one**, from 20% down to 8%. Under the previous blueprint it
was thirteen to one, and that difference is the single most important thing to carry over
from any older preparation material you have already read: **there is no longer a domain
cheap enough to skip.** The smallest domain on this blueprint, at 8%, is worth more than
three of the previous edition's four smallest put together.

Two domains repay attention out of proportion to their size, because they are where the
blueprint changed most and where older material is thinnest. **Eval, Testing, and Debugging
quadrupled**, from 2.6% to 10%, and now asks you to construct an evaluation rather than only
to debug one. **Claude Code more than doubled**, from 3.1% to 8%, and added a second skill
about authoring and packaging extensions.

## Every Chapter, in Order, With What It Owns

The other direction, for when you know which chapter you are in and want to know what it is
answerable for. The weight column is the **domain's** weight, since the blueprint no longer
divides a domain's weight among its skills; a chapter owning one of a domain's four skills is
not thereby worth a quarter of it.

| Ch | Title | Owns | Domain | Domain weight |
|---|---|---|---|---|
| 1 | What This Exam Tests That an Interview Does Not | 5.1 | 5 | 12% |
| 2 | Four Parts to Every Call, and Three Places It Breaks | 2.4 | 2 | 20% |
| 3 | Messages, Streaming, Batches: Who Is Waiting Decides | 2.1 | 2 | 20% |
| 4 | A Model Choice Is Three Numbers You Were Not Given | 5.2 | 5 | 12% |
| 5 | Instruction Placement Is a Trust Decision | 6.2 | 6 | 15% |
| 6 | Schema-Valid Is Not the Same as Correct | 6.3 | 6 | 15% |
| 7 | The Window Is a Budget, and Everything Competes | 6.1 | 6 | 15% |
| 8 | Cost Follows What You Resend, Not What You Ask | 5.3 | 5 | 12% |
| 9 | The Description Is the Input, Not the Documentation | 8.1 | 8 | 10% |
| 10 | One Server, Many Clients, Transport by Locality | 8.2 | 8 | 10% |
| 11 | Four Mechanisms, Decided by What Must Execute | 8.3 | 8 | 10% |
| 12 | Known Steps Take a Chain; Unknown Ones an Agent | 1.1, 1.3 | 1 | 17% |
| 13 | The Loop, the Harness, and What You Stop Owning | 1.2 | 1 | 17% |
| 14 | Permission Modes and Where the Human Gate Goes | 3.1 | 3 | 8% |
| 15 | The Constraints Nobody States Decide the Design | supports 1.1 | 1 | 17% |
| 16 | Boundaries, Sessions, and Where Instructions Land | 2.2 | 2 | 20% |
| 17 | REST, Versioning, Review: the Exam Beyond Claude | supports 2.3, 2.4 | 2 | 20% |
| 18 | An Unpinned Version Is an Untracked Change | 2.3 | 2 | 20% |
| 19 | A Test Says It Broke; a Trace Says Where | 4.1, 4.2 | 4 | 10% |
| 20 | The Attack Arrives as Content You Asked For | 7.1 | 7 | 8% |
| 21 | A Rule in a Prompt Is Not Enforcement | 7.2 | 7 | 8% |
| 22 | One Credential: What It Reaches, and for How Long | 7.3 | 7 | 8% |
| 23 | Deploy Is a Phase Boundary, Not the End | supports 2.3 | 2 | 20% |
| 24 | Six Names, Fewer Mechanisms, One Packaging Decision | 3.2 | 3 | 8% |
| 25 | Answer From the Documents, or Say You Cannot | 6.4 | 6 | 15% |

Total skills: **24**, every one owned by exactly one chapter. The eight domain weights sum to
**100%**.

Three chapters own no skill of their own and are listed as supporting one. That is a change in
the blueprint rather than in the book: Chapters 15, 17 and 23 were written against skills the
7 December edition deleted as separate line items and absorbed into Architecture and Runtime
Selection and into Configuration and SDLC Integration. **Requirements elicitation, REST
semantics, versioning, review discipline and deployment practice are all still examinable**;
they are examined inside other skills now, and these three chapters are where this book
teaches them.

## Endnotes for this chapter

1. The exam guide effective 7 December 2026 records its revision as "Revised objectives, descriptions, and sample items" and publishes a blueprint of eight domains with a weight for each domain and no weight for any individual skill; the eight weights are Agents and Workflows 17%, Applications and Integration 20%, Claude Code 8%, Eval, Testing, and Debugging 10%, Model Selection and Optimization 12%, Prompt and Context Engineering 15%, Security and Safety 8%, and Tools and MCP 10%. The preceding edition, effective November 2026, published 25 skills each carrying its own percentage, with domain weights of 14.7%, 33.1%, 3.1%, 2.6%, 16.8%, 11.0%, 8.1% and 10.6%. Anthropic, *Claude Certified Developer – Foundations Exam Guide*, version 1.1, effective 7 December 2026 (accessed 2026-11-30), [https://cc.sj-cdn.net/instructor/6nizmqk8tpzpfjvt6qmmav7rh/public/1794946771/Claude_Certified_Developer_-_Foundations_Exam_Guide_Updated_Dec_7.pdf](https://cc.sj-cdn.net/instructor/6nizmqk8tpzpfjvt6qmmav7rh/public/1794946771/Claude_Certified_Developer_-_Foundations_Exam_Guide_Updated_Dec_7.pdf)
