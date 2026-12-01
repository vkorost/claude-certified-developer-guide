# Chapter 25: Answer From the Documents, or Say You Cannot

**Summary**: *A grounded answer is not a careful answer. It is an answer with three parts: it comes from the documents you supplied, it says which passage it came from, and it declines when the documents do not contain it. The third part is the one teams leave out, and leaving it out is what converts a retrieval gap into a confident invention. This chapter settles how the citations mechanism is enabled and what it can point at, why a request for grounded JSON is rejected by the API rather than merely degraded, how a search that found nothing gets reported, and the three questions that decide whether you put the whole corpus in the window or retrieve from it. Ask for grounded output in a strict schema and the answer is a 400, not a compromise.*

## A Grounded Answer Has Three Parts, and the Third Is Permission to Fail

Chapter 6 established that a response can satisfy every rule you wrote and still be wrong, and that a check only counts when its truth comes from outside the model. This chapter is the construction of the request that makes such a check possible, and it has three requirements rather than one.

**Restrict the answer to the supplied material.** Instruct Claude explicitly to use only the provided documents and not its general knowledge.<sup>[1]</sup>

**Make each claim traceable.** Have Claude cite the quote or source behind every claim, and, as a stronger variant, have it re-read its own draft and **find a supporting quote for each claim, retracting any claim it cannot support**.<sup>[1]</sup> For documents over about 20,000 tokens, asking Claude to **extract word-for-word quotes first** and then reason only over the extracted quotes grounds the work in the actual text.<sup>[1]</sup>

**Give it permission to decline.** Explicitly allow Claude to admit uncertainty, in the prompt, in words: a sentence such as *if the report lacks the necessary information, say you do not have enough information to assess this confidently*. Anthropic's own documentation puts this first among basic strategies and reports that it **can drastically reduce false information**.<sup>[1]</sup>

That third requirement is the one that separates this skill from ordinary prompt engineering. A corpus that does not contain the answer is the **normal case**, not the failure case, and a request with no sanctioned way to say so has left the model one option that satisfies the instruction. **The named mistake is an answer with no exit.** It appears in scenarios as a grounded pipeline that returns plausible, well-formatted, unsupported statements for exactly the questions the corpus does not cover.

One caveat travels with all of it, and the documentation states it rather than implying it: **these techniques significantly reduce hallucinations and do not eliminate them.** Critical information still gets validated.<sup>[1]</sup>

## Citations Are a Mechanism, Not a Request, and the Default Differs by Block Type

Asking in prose for sources produces sources the model composed. The **citations** feature is different in kind: the API chunks your documents, Claude emits citations in a standardised internal format, and those are parsed back into cited text with document locations.<sup>[2]</sup>

It runs in three stages. You supply documents with **`citations.enabled=true`**; the API **chunks** each document to fix the smallest thing a citation can point at; and Claude replies with text blocks, each carrying a claim and the list of citations supporting it.<sup>[2]</sup>

Two defaults are worth committing to memory because they point in opposite directions.

For **`document` blocks**, you set `citations.enabled` to switch the feature on, and **a request cannot mix documents that have citations enabled with documents that do not**.<sup>[2]</sup> For **`search_result` blocks**, the retrieval-shaped path discussed below, **citations are disabled by default**, and the same all-or-nothing rule applies: **either every search result in a request has citations enabled or every one has them disabled**, and mixing them is an error.<sup>[3]</sup>

Two further limits settle a family of scenarios. **Claude can cite text but not images**, including images inside a PDF.<sup>[2]</sup> And only text inside a document's **`source`** is citable: **`title` and `context` are passed to the model but are not available as cited content**, with `title` length-limited so that **`context` is where document metadata belongs**, as text or stringified JSON.<sup>[2]</sup>

So the anti-pattern is **metadata placed where it cannot be cited**. A pipeline that needs to report which contract version a clause came from, and puts the version in `title`, has put it in the one field a citation will never return.

The cost shape is unusually favourable and worth knowing for the optimisation scenarios of Chapter 8. Enabling citations **raises input tokens slightly**, from system prompt additions and chunking. But **`cited_text` does not count toward output tokens**, and when passed back on later conversation turns **it does not count toward input tokens either**.<sup>[2]</sup> Citations also compose with **prompt caching, token counting and batch processing**.<sup>[2]</sup> The caching detail is specific: **citation blocks in a response cannot be cached, but the source documents they reference can**, so `cache_control` goes on the top-level document content blocks.<sup>[4]</sup>

## Chunking Decides What a Citation Can Point At, and You Choose It by Document Type

The granularity of a citation is not a parameter. **It is a consequence of which document type you used**, and this is the mechanism behind most scenarios on this material.<sup>[2]</sup>

| Document type | Chunking the API applies | What a citation returns |
|---|---|---|
| **PDF** | Text extracted, then chunked into **sentences** | **Page number range**, 1-indexed, exclusive end |
| **Plain text** | Chunked into **sentences** | **Character index range**, 0-indexed, exclusive end |
| **Custom content** | **None.** Your content blocks are used as they are | **Content block index range**, 0-indexed, exclusive end |

Document indices themselves are **0-indexed across all document blocks in the request**, spanning every message.<sup>[2]</sup>

**Read the third row as the control you reach for when sentence chunking is wrong for your material.** Bullet points and transcripts are the documented examples: a sentence chunker cuts them in the wrong places, and a **custom content** document lets you declare the boundaries yourself.<sup>[2]</sup>

That table also answers the retrieval-shaped question directly, and the documentation is explicit about it. If you want Claude to **cite specific sentences from within your retrieved chunks**, put **each chunk into its own plain text document**. If you want **no further chunking**, so a citation points at a whole retrieved chunk, put the chunks into **custom content documents**.<sup>[2]</sup>

A related control on the retrieval path is the same decision wearing different clothes: when supplying `search_result` blocks, **breaking long content into several text blocks gives Claude finer citation boundaries** than one long block does.<sup>[3]</sup>

## Citations and Structured Outputs Are Mutually Exclusive, and the API Returns 400

This is the hardest fact in the chapter and the one most likely to be tested, because the obvious design fails at the API rather than in the output.

**Citations cannot be used together with structured outputs.** Enable citations on any user-supplied document, whether a `document` block or a `search_result` block, and also pass `output_config.format`, and **the API returns a 400 error**. The reason is structural: citations work by **interleaving citation blocks with text output**, which cannot coexist with the strict JSON schema constraints of structured outputs.<sup>[5]</sup>

So the requirement *ground the answers in these documents and hand a downstream program validated JSON* is, as stated, **not satisfiable in one call**. There are two documented ways forward and they are not interchangeable.

**Ask for one line per field and parse the lines.** Prompt Claude to answer with one `field: value` line per field and to cite the document for each line. Each value then arrives in its own text block with its own citations, and your code reassembles them.<sup>[6]</sup> The parsing procedure matters, and its last step most of all: read the text blocks in order accumulating lines, attach each block's citations to every line containing part of its text, split each line at its first colon, and then **check that each field has a value and at least one citation, because the API guarantees neither**.<sup>[6]</sup>

**Or separate the two concerns into two calls**, grounding first and shaping second, which is Chapter 6's territory and costs a second request.

And there is a prompting trap sitting next to the API one. **A prompt that asks for only JSON succeeds and returns few or no citations.** Instructions of the form *return only a JSON object and no other text* suppress the interleaved text blocks the citations ride on, so the request does not fail; it quietly stops being grounded.<sup>[6]</sup> The same warning appears on the search-results path.<sup>[3]</sup> That makes **a grounded request shaped like a JSON request** the quieter and more dangerous of the two failures: the loud one is a 400 you cannot ignore, and this one is a green pipeline producing uncited answers.

## Retrieval Arrives as Content Blocks, by Tool Call or Direct Supply

Retrieved material reaches Claude as **`search_result` blocks**, and there are two documented methods.<sup>[3]</sup>

**From a tool call.** Your custom tool returns search results, which is how a dynamic retrieval application is built: the search runs per question and returns what it found.<sup>[3]</sup>

**As top-level content.** You put search results straight into a user message, for content you have already fetched or cached, and for batch processing.<sup>[3]</sup>

The schema is small. **`type`** must be `search_result`; **`source`** is required and is **any stable string**, a URL or an internal identifier such as `kb://article-1234`; **`title`** is required; **`content`** is a required array of text blocks; and **`citations`** is optional configuration.<sup>[3]</sup>

One structural rule catches people on the tool path. In a user message, `search_result` blocks sit happily beside any other block type. **In a `tool_result`, they cannot: if any block in the content array is a `search_result`, every block must be**, and mixing types returns a validation error. To return supporting prose alongside tool-sourced results, put it as a **text block inside one of the search results' own `content` arrays**, where it becomes citable as well.<sup>[3]</sup>

## A Search That Found Nothing Is a Text Block, Not an Error

The *not found* half of this skill has a mechanism on the retrieval path too, and it is the opposite of what an engineer's instinct suggests.

When a search fails or returns nothing, **return a plain text block describing the outcome**, such as a block reading *No results found.*, rather than raising an error. Claude then **explains the empty result to the user and the conversation continues**.<sup>[3]</sup> Raise instead and you have converted a normal, informative outcome into a broken turn.

That pairs with the prompt-level permission from the first section, and the two are not substitutes. The **prompt** gives Claude licence to say the documents do not answer the question. The **tool contract** gives it something true to say when the search came back empty. A pipeline with the first and not the second declines for the wrong reason; with the second and not the first, it receives *No results found.* and still feels obliged to produce an answer.

A third control belongs here: **return only the most relevant results**, because an unbounded result set overflows the context that Chapter 7 budgets.<sup>[3]</sup>

## The Full-Context Decision Is Three Questions, and Size Is Only the First

The blueprint asks you to decide between supplying the whole document set and retrieving only the relevant passages, **on corpus size, cost and freshness**. Those are three independent questions and a scenario usually settles on the second or third.

**Size** is the crude filter and the one candidates over-weight. A corpus that fits comfortably in the window, with room for the conversation that has to share it, can simply be supplied. Chapter 7 owns why *fits* is not the same as *fits well*: everything in a request draws on one budget, and accuracy degrades as the window fills.

**Cost** is where the answer usually turns, and it turns on **what gets resent**. A corpus supplied in full is re-paid on every request unless it is cached, which is Chapter 8's subject and the reason **prompt caching is the hinge of this decision rather than an optimisation bolted on afterwards**. A **stable** corpus resent behind a cache breakpoint is cheap enough that retrieval buys little; a corpus too large to cache, or one whose content shifts between requests so the cache never hits, is expensive on every call.

**Freshness** is the question that decides against retrieval more often than people expect, and it has two edges. An index is **a derived copy that is only as current as its last rebuild**, so a corpus that changes often needs an ingestion pipeline whose lag becomes part of your answer's correctness. And retrieval carries a dependency the full-context path does not: **Anthropic does not offer its own embedding model**, so semantic retrieval means selecting and operating a third-party embeddings provider, with its own models, latency and lifecycle.<sup>[7]</sup>

| If the scenario stresses | It is pointing at | Because |
|---|---|---|
| A corpus small and stable, asked about repeatedly | **Full context, behind a cache breakpoint** | The resend is the only cost and caching removes most of it |
| A corpus far larger than the window | **Retrieval** | No breakpoint helps with material that cannot be supplied at all |
| Documents changing hourly, answers that must reflect the change | **Full context, or retrieval with an explicit lag budget** | An index is as current as its last rebuild |
| Cost dominated by input tokens on repeated near-identical requests | **Caching before retrieval** | Retrieval adds an index and a vendor to solve a resend problem |
| Needing to cite the exact sentence inside a retrieved passage | **Each chunk as its own plain text document** | Sentence chunking applies within a plain text document |
| Needing a citation to point at a whole retrieved passage | **Custom content documents** | The API does no further chunking on those |

**The two paths are not exclusive.** Retrieved chunks are supplied as documents or as search results, and everything in this chapter about enabling citations, chunking granularity and declining to answer applies the same way to both.

## How Wrong Answers Are Built on This Material

Wrong options here are **real techniques aimed at the wrong half of the problem**. Four assumptions cover most of them.

- **Grounding treated as a tone rather than a mechanism**. A firmer instruction to be accurate, a request to be careful, a reminder not to speculate. **None of them makes a claim traceable.** The mechanism is a document with citations enabled, or an explicit quote-first step.
- **The decline path omitted**. The scenario describes a corpus that may not contain the answer and the option supplies no sanctioned way to say so, at the prompt or in the tool contract. **A model with no permitted way to fail will answer.**
- **Two incompatible guarantees requested at once**. Grounded citations **and** a strict schema, which is a 400; or grounded citations **and** a JSON-only instruction, which is a quiet loss of citations. **Separate the call that grounds from the call that shapes.**
- **A retrieval answer to a resend problem**. Repeated near-identical requests over a stable corpus are a **caching** scenario, and an option that reaches for an index, an embedding provider and an ingestion pipeline has added three dependencies to a problem one breakpoint solves.

**Match** on what the **scenario** is doing, never on the **industry** it is **dressed** in.

| When the scenario says | The answer is usually | The trap is usually |
|---|---|---|
| Answers must come only from the supplied documents | Explicit instruction to ignore general knowledge, plus citations enabled | Asking for accuracy more firmly, or lowering temperature |
| The corpus may not contain the answer | Explicit permission to say so, in the prompt, in words | Relying on the model's judgement, or treating the gap as a bug |
| A search returns nothing | A text block reporting the empty result, so the turn continues | Raising an error, or returning an empty array with no explanation |
| Every claim must be auditable to a passage | Citations enabled, with a quote-first step for long documents | Asking Claude to list its sources in prose at the end |
| A downstream program needs grounded values as JSON | One `field: value` line per field with per-line citations, parsed in code; or two calls | One call with citations and `output_config.format`, which returns 400 |
| Citations must point at a bullet or a transcript turn | A custom content document, boundaries declared by you | A plain text document, where sentence chunking cuts in the wrong place |
| Citations must point inside a retrieved chunk | Each chunk as its own plain text document | One custom content document holding every chunk |
| Document metadata must appear in the citation | The `context` field, or text inside `source` | `title`, which is passed to the model but never cited |
| A stable corpus is queried repeatedly and cost is rising | A cache breakpoint over the supplied corpus | Building an index and adding an embeddings vendor |
| The corpus changes constantly and answers must be current | Supplying it directly, or an explicit index-lag budget | An index treated as if it were the source |

One **habit transfers** past the table. For any option that claims to ground an answer, ask **what a reader could click**. If the answer is a passage with a document index and a location in it, the option is grounding. If the answer is a sentence the model wrote about where it got something, the option is a tone.

## What to Remember

- A **grounded answer has three parts**: restricted to the supplied documents, **traceable to a passage**, and **permitted to decline**. The third is the one left out, and omitting it converts a corpus gap into a confident invention.
- **Permission to decline is given in words, in the prompt.** Anthropic lists allowing Claude to admit uncertainty first among basic strategies and reports it can drastically reduce false information. For documents over roughly **20,000 tokens**, have Claude **extract word-for-word quotes first** and reason only over those. A stronger variant has Claude **find a supporting quote for each claim after drafting and retract any claim it cannot support**. None of this eliminates hallucination.
- **Citations are a mechanism, not a request.** The API **chunks** the documents and parses the model's standardised citations back into cited text with locations. Set **`citations.enabled`**; **a request cannot mix enabled and non-enabled documents**. On **`search_result` blocks citations are off by default**, and the setting is likewise **all-or-nothing** across a request.
- **Claude can cite text but not images**, PDF images included. Only text in **`source`** is citable: **`title` and `context` reach the model but are never cited content**, and since `title` is length-limited, **`context` is where metadata goes**.
- **Chunking is chosen by document type, not by a parameter.** **PDF** gives sentence chunks and **page ranges** (1-indexed); **plain text** gives sentence chunks and **character ranges** (0-indexed); **custom content** applies **no chunking** and gives **content-block ranges**. Document indices are **0-indexed across every document block in the request**. Bullets and transcripts want custom content.
- **For retrieved chunks**: one chunk **per plain text document** to cite a sentence inside it; **custom content documents** to cite a whole chunk. On the search-result path, **split long content into several text blocks** for finer boundaries.
- **Citations and structured outputs cannot be combined**: citations enabled plus `output_config.format` returns **400**, because citations interleave citation blocks with text and strict schemas forbid that. For grounded values a program can consume, prompt for **one `field: value` line per field with a citation each** and parse the lines, then **verify that each field has a value and a citation, because the API guarantees neither**, or **ground in one call and shape in another**.
- **A JSON-only instruction does not fail; it silently removes the citations.** *Return only a JSON object* succeeds and yields few or none. The 400 is the loud failure and this is the dangerous one.
- **Retrieval arrives as `search_result` blocks**, either **returned by a tool** for dynamic retrieval or **supplied directly** for pre-fetched and batch work. **`source`** is any stable string, a URL or an identifier like `kb://article-1234`. In a `tool_result`, **if one block is a `search_result` they all must be**; put supporting prose in a search result's own `content`, where it becomes citable.
- **An empty search is reported, not raised.** Return a **text block** saying nothing was found and the conversation continues. The prompt's permission to decline and the tool's empty-result contract are **both needed and neither substitutes for the other**. Return **only the most relevant results**, since an unbounded set overflows the window.
- **Cost is usually what decides full context against retrieval, and it decides on what gets resent.** A **stable** corpus behind a **cache breakpoint** makes retrieval a poor trade; a corpus that cannot fit, or whose churn prevents cache hits, makes it necessary. **Citation blocks cannot be cached; the source documents can**, so `cache_control` goes on the top-level document blocks.
- **Freshness cuts against retrieval more often than size does.** An index is **a derived copy, current only to its last rebuild**, and its lag becomes part of your answer's correctness. **Anthropic offers no embedding model of its own**, so semantic retrieval adds a third-party provider, with its own latency and lifecycle, to the system.
- **Citations compose** with **prompt caching, token counting and batch processing**, and are cheap in the direction that matters: input tokens rise slightly, while **`cited_text` counts toward neither output tokens nor the input tokens of later turns**.

## Endnotes for this chapter

1. Basic strategies for minimising hallucinations, listed in order: allowing Claude to say "I don't know" by explicitly giving it permission to admit uncertainty, described as a technique that can drastically reduce false information and illustrated by an instruction to say "I don't have enough information to confidently assess this"; using direct quotes for factual grounding on tasks involving long documents over 20,000 tokens by asking Claude to extract word-for-word quotes before performing its task, and to state that no relevant quotes were found when it cannot find them; and verifying with citations by having Claude cite quotes and sources for each claim, including the variant in which Claude reviews each claim after drafting, finds a direct supporting quote, and removes any claim it cannot support. Advanced techniques include chain-of-thought verification, best-of-N verification, iterative refinement, and external knowledge restriction, explicitly instructing Claude to use only information from the provided documents and not its general knowledge. The page states that although these techniques significantly reduce hallucinations they do not eliminate them entirely, and that critical information should always be validated. Anthropic, *Reduce hallucinations* (Claude Platform Docs, accessed 2026-11-30), [https://platform.claude.com/docs/en/test-and-evaluate/strengthen-guardrails/reduce-hallucinations](https://platform.claude.com/docs/en/test-and-evaluate/strengthen-guardrails/reduce-hallucinations)

2. Citations working in three stages: supplying documents with `citations.enabled=true` on each, a request being unable to mix documents with citations enabled and documents without, and Claude being able to cite text but not images; the API chunking document contents to define the minimum granularity of a citation, with PDFs having text extracted and chunked into sentences and citations carrying a 1-indexed page number range, plain text documents chunked into sentences with citations carrying a 0-indexed character index range, and custom content documents using the provided content blocks as they are with no further chunking and citations carrying a 0-indexed content block index range; document indices being 0-indexed across the list of all document content blocks in the request spanning all messages, character indices and content block indices having exclusive end indices and page numbers having exclusive end pages; the guidance that automatic sentence chunking suits plain text and PDFs while custom content documents give control over granularity for material such as bullet points or transcripts, and that a retrieved chunk should be placed in its own plain text document to allow citation of specific sentences within it or in custom content documents when no further chunking is wanted; text within a document's `source` being citable while `title` and `context` are passed to the model but not used toward cited content, with `title` limited in length so `context` is useful for document metadata as text or stringified JSON; enabling citations incurring a slight increase in input tokens from system prompt additions and document chunking while being efficient with output tokens, the `cited_text` field not counting toward output tokens and also not counting toward input tokens when passed back in subsequent conversation turns; and citations working with prompt caching, token counting and batch processing. Anthropic, *Citations* (Claude Platform Docs, accessed 2026-11-30), [https://platform.claude.com/docs/en/build-with-claude/citations](https://platform.claude.com/docs/en/build-with-claude/citations)

3. Search results supplied either from tool calls, which allows dynamic retrieval applications, or as top-level content in user messages for pre-fetched or cached content, with Claude citing them automatically when citations are enabled and no special prompting needed, and the warning that a prompt asking for only JSON might produce few or no citations; the search result schema with required `type` of `search_result`, required `source` accepting any stable string such as a URL or an internal identifier like `kb://article-1234`, required `title`, and required `content` as an array of text blocks, plus optional `citations` configuration; citations being disabled by default for search results and being all-or-nothing, so either all search results in a request have citations enabled or all have them disabled, with mixing resulting in an error; `search_result` blocks being able to sit alongside any other content block in user messages while a `tool_result` whose content array contains a `search_result` must contain only `search_result` blocks, mixing returning a validation error, and supporting text instead being included as a text block inside one of the search results' `content` arrays where it also becomes citable; `cache_control` being applicable on a search result block alongside `citations`; and the best practices of returning only the most relevant results to avoid context overflow, breaking long content into logical text blocks to give Claude finer citation boundaries, using clear permanent source URLs and descriptive titles, and handling a failed or empty search by returning a plain text block describing the outcome such as "No results found." instead of raising an error, so that Claude explains the empty result and the conversation continues. Anthropic, *Search results* (Claude Platform Docs, accessed 2026-11-30), [https://platform.claude.com/docs/en/build-with-claude/search-results](https://platform.claude.com/docs/en/build-with-claude/search-results)

4. Citation blocks generated in responses not being cacheable directly while the source documents they reference can be cached, with the guidance to apply `cache_control` to top-level document content blocks. Anthropic, *Citations: using prompt caching with citations* (Claude Platform Docs, accessed 2026-11-30), [https://platform.claude.com/docs/en/build-with-claude/citations](https://platform.claude.com/docs/en/build-with-claude/citations)

5. Citations and structured outputs being incompatible: enabling citations on any user-provided document, whether `document` blocks or `search_result` blocks, while also including the `output_config.format` parameter or the deprecated `output_format` parameter causes the API to return a 400 error, because citations require interleaving citation blocks with text output, which is incompatible with the strict JSON schema constraints of structured outputs. Anthropic, *Citations: feature compatibility* (Claude Platform Docs, accessed 2026-11-30), [https://platform.claude.com/docs/en/build-with-claude/citations](https://platform.claude.com/docs/en/build-with-claude/citations)

6. Obtaining a citation for each extracted value by prompting Claude to answer with one line per field in the form "field: value" and to cite the document for each line, with the explicit advice to avoid user or system prompts asking for only JSON such as "Return only a JSON object, no other text", because such a request succeeds but the response might contain few or no citations; each value arriving in its own text block with its own citations; and the parsing procedure of reading the text blocks in order and adding each block's text to the current line, starting a new line at each newline, attaching each block's citations to every line containing part of its text, skipping lines with no colon, splitting each remaining line at its first colon into a field name and value and trimming both, skipping lines whose name is not one of the expected fields, and checking that each field has a value and at least one citation because the API does not guarantee either. Anthropic, *Citations: get structured data with citations* (Claude Platform Docs, accessed 2026-11-30), [https://platform.claude.com/docs/en/build-with-claude/citations](https://platform.claude.com/docs/en/build-with-claude/citations)

7. Anthropic not offering its own embedding model, with third-party embeddings providers named as the route to semantic retrieval, and the factors to weigh when selecting one, including training dataset size and domain specificity, inference performance covering embedding lookup speed and end-to-end latency as a particular consideration for large-scale production deployments, and customisation options such as continued training on private data. Anthropic, *Embeddings* (Claude Platform Docs, accessed 2026-11-30), [https://platform.claude.com/docs/en/build-with-claude/embeddings](https://platform.claude.com/docs/en/build-with-claude/embeddings)
