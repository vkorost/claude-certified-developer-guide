# Chapter 24: Six Names, Fewer Mechanisms, One Packaging Decision

**Summary**: *A repeatable team procedure has to be written down somewhere, and Claude Code offers what looks like six places to put it: a Skill, a plugin, a rules file, a hook, a subagent, or a slash command. Two of those six are not mechanisms at all. A slash command is how a Skill is invoked, and a plugin is a container for the other components rather than an alternative to them. This chapter settles which mechanism a procedure actually needs, which two switches decide who may invoke it, why a grant that lasts one turn is not a policy, and what happens to your file when it leaves your machine for a distribution path that accepts six frontmatter fields and rejects the rest with a hard error. Pick the container when you needed the component and you have added a manifest, a marketplace and a version number to a problem that was one file.*

## Two of the Six Names Are Not Mechanisms, and Knowing Which Two Removes Most of the Comparison

A procedure that a team repeats, say a release checklist or a review standard, can be written into a **Skill**, a **plugin**, a **rules file**, a **hook**, a **subagent definition**, or a **slash command**. Six names, and a scenario that lists several of them as options is asking you to choose. The first move is not to compare them. It is to notice that **the list double-counts**.

A **slash command** is not a thing you build instead of a Skill. **It is how a Skill is invoked.** A Skill saved at `.claude/skills/deploy/SKILL.md` is typed as `/deploy`, and the `name` field in its frontmatter, meaning the YAML block between `---` markers at the top of the file, sets the command the menu shows.<sup>[1]</sup> Standalone command files in `.claude/commands/` do still work and accept the same fields apart from `name` and `paths`, but **Skills are their documented successor**, and Anthropic's own slash-command documentation now resolves to the Skills page.<sup>[1]</sup>

A **plugin** is not a seventh component either. **It is a directory that holds the others** and that Claude Code installs and loads as one unit: Skills, agent definitions, hooks, a hooks module, and MCP servers, under a manifest at `.claude-plugin/plugin.json`.<sup>[2]</sup> A plugin carrying a hooks module written as JavaScript functions is called a **mod**.<sup>[2]</sup>

So the six names resolve to **four mechanisms and one container**, and the four differ along one axis that decides nearly every scenario: **what has to be true for the thing to take effect.**

| Mechanism | Where it lives | What makes it take effect |
|---|---|---|
| Rules file | `.claude/rules/*.md` | Loaded as context, every session or on a `paths` glob match<sup>[3]</sup> |
| Skill | `.claude/skills/<name>/SKILL.md` | Its description sits in context; the body loads when invoked by you or by Claude<sup>[1]</sup> |
| Subagent | `.claude/agents/*.md` | Delegation, into a **separate context window** with its own tool access<sup>[4]</sup> |
| Hook | A settings file, or Skill or agent frontmatter | A **lifecycle event fires**, whether or not Claude agrees<sup>[5]</sup> |

**Read that fourth column as the whole decision.** Three of the four are things Claude reads and may act on. One of them is a command that runs. A scenario whose requirement is that something *always* happens has already chosen.

## A Hook Is the Only One That Runs Whether or Not Claude Agrees

Claude Code fires hooks at named points in a session's life: `SessionStart` and `Setup` before the work, `UserPromptSubmit` on each of your messages, `PreToolUse` and `PostToolUse` around every tool call, `SubagentStart` and `SubagentStop` around delegation, `PreCompact` and `PostCompact` around a context summary, and `SessionEnd` at the close, among others.<sup>[5]</sup>

The mechanism that matters for scenarios is the **exit code**. A hook that exits `2` is a **blocking error**, and on `PreToolUse` Claude Code **refuses the tool call the hook was checking**. Any other failure is non-blocking and the action proceeds, unless the hook declares `onFailure: "block"`.<sup>[5]</sup>

That is the dividing line between a hook and everything above it in the table. A rules file and a Skill are **instructions a model reads**. A `PreToolUse` hook exiting `2` is **a decision already taken**. So **a standard that must hold even when the model judges otherwise is a hook**, and writing it more firmly into a context file does not approach the same guarantee. Chapters 14 and 21 own that argument; this chapter owns where the hook is **declared**, which is a different question with its own trap.

Hooks can be declared in a settings file, in a Skill's frontmatter, or in an agent's frontmatter, and the choice decides both reach and lifetime.<sup>[5]</sup>

| Declared in | Reaches | Lifetime |
|---|---|---|
| `~/.claude/settings.json` | Every project, **your machine only**, shared with nobody | Always on |
| `.claude/settings.json` | Everyone who checks out the repository | Always on |
| Skill frontmatter | Whoever invokes that Skill | Registered on invocation, then **kept for the rest of the session** |
| Agent frontmatter | That subagent | That subagent's run |

One option exists only in the Skill case. **`once: true` removes the hook after its first successful run**, and a run that fails, blocks with exit code `2`, or times out leaves it in place so it fires again. The field is **honoured only in Skill frontmatter and silently ignored in settings files and agent frontmatter**.<sup>[5]</sup> And `disableAllHooks` turns the lot off at once; **there is no way to disable an individual hook** while leaving it configured.<sup>[5]</sup>

The named failure here is **a team standard parked in the user settings file**. It works perfectly for the person who wrote it, travels to none of their colleagues, and appears in no review. It is the same mistake as a machine-local environment variable from Chapter 14, wearing a hook.

## Who May Invoke It Is Two Switches, and One of Them Also Hides the Description

By default **both you and Claude can invoke a Skill**. Two frontmatter fields restrict that, and they are independent rather than two settings of one dial.<sup>[1]</sup>

| Frontmatter | You can invoke | Claude can invoke | In context |
|---|---|---|---|
| (default) | Yes | Yes | Description in context, body on invocation |
| `disable-model-invocation: true` | Yes | **Not on its own** | **Description not in context** |
| `user-invocable: false` | **No** | Yes | Description in context, body on invocation |

**The third column is the part that gets missed.** `disable-model-invocation: true` does not merely withhold Claude's permission; it **keeps the description out of context altogether**, which means it also costs you nothing per turn. `user-invocable: false` leaves the description loaded, because Claude still needs to know the Skill is there.<sup>[1]</sup>

Each switch answers a different scenario.

**A procedure with side effects wants `disable-model-invocation: true`.** Deploying, committing, sending a message to a channel: the documentation's own examples, and the reason is timing rather than capability. **You do not want Claude deciding to deploy because the code looks ready.**<sup>[1]</sup>

**Background knowledge wants `user-invocable: false`.** A Skill explaining how a legacy system behaves should reach Claude whenever it is relevant, but `/legacy-system-context` is not an action anybody would take, and leaving it in the menu advertises a command that does nothing useful.<sup>[1]</sup>

So the anti-pattern is **a switch chosen to suppress one symptom**. A Skill that Claude keeps loading when nobody asked is not necessarily model-invocable in error; it may be described too broadly. `description` and `when_to_use` are what Claude matches on, they are **appended together and truncated at 1,536 characters** in the listing, and **the key use case goes first** for exactly that reason.<sup>[1]</sup>

## A Grant That Clears on Your Next Message Is Not a Policy

`allowed-tools` in a Skill's frontmatter lists tools Claude may use **without prompting, during the turn that invoked the Skill**. The grant **clears when you send your next message**, and invoking the Skill again re-applies it for that turn.<sup>[1]</sup>

Two properties of that field decide scenarios, and both run against the intuition.

**It grants, it does not restrict.** Every other tool remains callable and your permission settings still govern anything not listed.<sup>[1]</sup> The field that removes tools from the pool is `disallowed-tools`, and it is the one to reach for when an unattended Skill must never call something.<sup>[1]</sup>

**Its lifetime is one turn, while the Skill's text stays.** When a Skill is invoked, the rendered `SKILL.md` **enters the conversation as a single message and remains there across later turns**, and **Claude Code does not re-read the file**.<sup>[1]</sup> The instructions persist; the permission does not.

Those two facts produce the two named mistakes of this section. **A per-turn grant mistaken for a session policy** shows up as a procedure that works on the turn you type `/name` and starts prompting immediately afterwards; the fix is an allow rule in the permission settings, which is what covers a whole session.<sup>[1]</sup> And **one-time steps written where standing instructions were needed** is the subtler one: because the file is read once and its text then sits in context unchanged, guidance meant to govern a long task has to be **written as a standing instruction rather than as a step**, or it reads as something already done.<sup>[1]</sup>

Context pressure finishes the picture. When a conversation is summarised to free room, Claude Code **re-attaches the most recent invocation of each Skill after the summary, keeping the first 5,000 tokens of each, against a combined budget of 25,000 tokens filled from the most recently invoked**. Invoke many Skills in one session and **the oldest are dropped entirely**.<sup>[1]</sup>

## A Subagent Buys Isolation, and Preloading Changes What Costs What

A subagent runs in its **own context window with its own tool access**, which is why a long exploration delegated to one returns a summary and leaves the main conversation clean.<sup>[4]</sup> Chapter 13 owns the agent architecture; what belongs here is the authoring decision, and it has one fact that reverses the usual economics.

In a normal session, **Skill descriptions load and bodies do not** until something invokes them. A subagent with **preloaded Skills works the other way: the full Skill content is injected at startup**.<sup>[1]</sup> So preloading is the right move when the subagent certainly needs the material and the wrong one when it merely might, and `disable-model-invocation: true` **also prevents a Skill from being preloaded into subagents**.<sup>[1]</sup>

A Skill can also run *as* a subagent without a separate agent file. Setting `context: fork` in its frontmatter runs it in a forked subagent context, `agent` names the type, and `background` defaults to true so the fork runs without the invoking turn waiting for it.<sup>[1]</sup>

## A Plugin Is the Answer to How Many, Not to Which

Skills, subagents, hooks and MCP servers **all work on their own**. A Skill in `~/.claude/skills/` is available in every project on the machine, with no plugin anywhere.<sup>[2]</sup> So the question a plugin answers is never *plugin or Skill*. It is **how many components ship together, and who installs them.**

**Reach for a plugin when several components are one unit**: when you want a setup somebody else built with one command and updates from its catalogue, when you are distributing your own setup across many projects, or when you need **versioned releases**.<sup>[2]</sup> The manifest carries the name, and optionally a version, a description, an author, a licence, keywords, and an `engines` range naming the Claude Code versions it supports.<sup>[6]</sup>

Distribution runs through a **marketplace**, which is a repository or directory holding a `.claude-plugin/marketplace.json` that lists plugins and where to fetch each one. **It is a catalogue rather than a hosted store.** You add a marketplace once and then install by qualified name, such as `commit-commands@claude-plugins-official`.<sup>[2]</sup> Marketplace names fall in three tiers, **official**, **community** and **third-party**, and the tier that catches people is the last: **a marketplace published by your own organisation is third-party.**<sup>[2]</sup> Whatever the tier, **what a plugin runs, it runs with your privileges**.<sup>[2]</sup>

Publishing your own catalogue is the step that completes a distribution story, and it is a file rather than a service: **a `.claude-plugin/marketplace.json` listing each plugin and where to fetch it**, in a repository or directory your colleagues add once.<sup>[8]</sup> A scenario that asks how a team standard reaches twenty repositories is answered by that file plus a project-scope enable, not by twenty installations.

And a plugin is not free while it sits unused. **An enabled plugin is part of every session, not only the sessions where you use it.** For each component Claude can invoke on its own, the **name and description are in context on every turn**, counted against your usage, **even in sessions where nothing from the plugin runs**; its MCP servers run alongside each session, and its hooks fire at their events.<sup>[2]</sup> Bodies still load only on use, so the per-turn cost is the listing rather than the content, but the listing is not nothing.

That gives the two failures of this section. **A plugin built around a single component** adds a manifest, a marketplace and a release process to something one file already did. And **enabled everywhere to be available somewhere** is the opposite overshoot: a plugin installed at user scope for a procedure used in one repository, paying the listing cost in every session on the machine.

## Scope Decides Who Receives It; Three Layers Decide Whether It Loads

A plugin is installed at one of three scopes, and the scope is a statement about audience rather than about convenience.<sup>[2]</sup>

| Scope | Enabled for |
|---|---|
| User | You, in every project on this computer |
| Project | Everyone who works in this repository, through the **committed `.claude/settings.json`** |
| Local | You, in this repository only |

**Project scope has a catch worth memorising**, because it is the kind of detail a scenario is built on: the committed settings file **enables** the plugin for your colleagues, but **each of them still installs it on their own machine**.<sup>[2]</sup> Enabling is not installing.

And a plugin has to be present at **three layers** before it hands you anything: in **settings**, which list the marketplaces added and the plugins enabled; on **disk**, under `~/.claude/plugins/`; and in the **session**, since plugins load at startup or on an explicit reload.<sup>[2]</sup> A procedure that is enabled but not fetched, or fetched but not reloaded, is the ordinary shape of "it works on my machine".

Two environments break the chain by design. **A cloud session, including one in the browser, does not load the plugins in your local settings.**<sup>[2]</sup> And while you are building a plugin, `--plugin-dir` loads it straight from a folder with no marketplace involved.<sup>[2]</sup>

## Packaging for Distribution Narrows the Frontmatter to Six Fields, and Rejects the Rest

This is the part of the blueprint's wording that is easiest to skim past. Authoring an extension and **packaging it for distribution** are not one act, because **the field set is different**.

Inside Claude Code, every frontmatter field in the Skills reference is accepted, at every level, plugin Skills included. Outside it, on the claude.ai upload path, through the Skills API, and when packaging with Anthropic's `package_skill.py`, only the six fields of the **Agent Skills** specification are permitted: **`name`, `description`, `license`, `compatibility`, `metadata` and `allowed-tools`**.<sup>[7]</sup>

And the failure mode is the important half. Claude Code **ignores a frontmatter field it does not recognise without reporting an error**.<sup>[1]</sup> The packaging path does the opposite: **including a field the specification does not allow fails with a hard error** rather than dropping it, naming the offending key.<sup>[7]</sup> Body features that are specific to Claude Code, dynamic context injection among them, **do not function in claude.ai chat or through the API** even when the frontmatter validates.<sup>[7]</sup>

So the named mistake is **authored for the terminal, packaged for the upload path**. A Skill carrying `argument-hint`, `context: fork` or `disable-model-invocation` works locally and fails to package, and the symptom arrives at the distribution step rather than at the authoring step, which is the worst place for it. **Restrict frontmatter to the six specification fields when a Skill is meant to travel**, and keep the richer fields for Skills that stay in a repository.<sup>[7]</sup>

## How Wrong Answers Are Built on This Material

Wrong options here name **real mechanisms correctly** and attach them to the wrong requirement. Four assumptions cover nearly all of them.

- **A container chosen where a component was needed**. The scenario describes **one procedure, one file**, and the option packages it: a plugin, a manifest, a marketplace. **Count the components** the scenario actually names. Fewer than two and the packaging is overhead.
- **An instruction offered where an event was required**. A standard that must hold **whatever the model decides** is answered with a context file, a rules file, or firmer wording in a Skill. All three are read rather than run.
- **A lifetime confused with a scope**. A grant lasting **one turn** offered as a session policy, a hook in **user settings** offered as a team standard, a Skill's text **persisting** while its permission does not. Ask how long the thing lasts and who else gets it, as two questions.
- **Authoring rules applied to a distribution path**. A field set that is **permissive locally and strict on packaging**, and a failure that is **silent in one direction and hard in the other**.

**Match** on what the **scenario** is doing, never on the **industry** it is **dressed** in.

| When the scenario says | The answer is usually | The trap is usually |
|---|---|---|
| A step must run on every edit regardless of what Claude decides | A hook on the matching event, blocking with exit code `2` | A rules file, a context file, or more emphatic wording in a Skill |
| A procedure carries instructions plus scripts and is used occasionally | A Skill directory, body loading only when invoked | A rules file that loads every session, or a plugin for one component |
| A deployment or commit routine must never fire on its own | `disable-model-invocation: true`, invoked by a person | Describing the Skill more narrowly, or relying on the model's judgement |
| Claude should know something that nobody would ever type | `user-invocable: false`, description still in context | Leaving it in the menu, or moving it into a context file |
| Several Skills, agents and hooks ship and update together | A plugin, distributed through a marketplace, with a version | Installing each component separately in every repository |
| A teammate's clone must have the extension enabled | The committed project settings file, with each person still installing it | Assuming the commit also installs it, or using user scope |
| An extension must work on claude.ai or through the Skills API | The six specification fields only, validated before packaging | Authoring against the full Claude Code field set and packaging later |
| An exploration must not fill the main conversation | A subagent, its own context window and tools | A Skill in the main session, or a longer context file |
| A Skill's guidance must govern a long task | Standing instructions, since the file is read once and not re-read | One-time steps, or expecting a re-read on later turns |

One **habit transfers** past the table. Before comparing options, ask **what has to be true for each one to take effect**: a file being read, a person typing a name, a model judging relevance, or an event firing. Three of those four are contingent, and a scenario containing the words *always* or *must* has ruled them out.

## What to Remember

- **The blueprint's six extension points are four mechanisms and one container.** A **slash command is how a Skill is invoked**, not an alternative to one, and command files in `.claude/commands/` still work but **Skills are their successor**. A **plugin is a directory holding Skills, agents, hooks, a hooks module and MCP servers** as one installable unit, under `.claude-plugin/plugin.json`; one with a JavaScript hooks module is a **mod**.
- **Sort the four by what makes them take effect**: a **rules file** is loaded as context every session or on a `paths` match; a **Skill** keeps its description in context and loads its body on invocation; a **subagent** runs on delegation in **its own context window with its own tools**; a **hook** runs when a **lifecycle event fires**. Only the last is not contingent on a judgement.
- **A hook exiting `2` blocks**, and on `PreToolUse` Claude Code **refuses the call**. Any other failure is non-blocking unless `onFailure: "block"`. **`once: true` is honoured only in Skill frontmatter** and ignored in settings and agent frontmatter. **`disableAllHooks` turns off all of them**; individual hooks cannot be disabled while configured.
- **Where a hook is declared decides reach**: **user settings** reach your machine only, the **committed project file** reaches every checkout, **Skill frontmatter** registers on invocation and persists for the session, **agent frontmatter** covers that subagent.
- **Two independent invocation switches.** `disable-model-invocation: true` stops Claude invoking it **and keeps the description out of context**; it also blocks **preloading into subagents**. `user-invocable: false` hides it from the menu **and leaves the description loaded**. Side effects want the first; background knowledge wants the second.
- **`allowed-tools` grants for one turn and clears on your next message**, and it **does not restrict** anything; `disallowed-tools` removes tools from the pool. A **session-wide** pre-approval is an **allow rule in the permission settings**.
- **A Skill's rendered text enters context once and stays**, and **Claude Code does not re-read the file**, so guidance for a long task is written as a **standing instruction** rather than a step. After a summary, the **most recent invocation of each Skill is re-attached**, **first 5,000 tokens each**, **25,000 tokens combined**, filled from the newest, so older Skills can be **dropped entirely**.
- **Subagents invert the loading economics**: descriptions load and bodies do not in a normal session, but a subagent with **preloaded Skills receives the full content at startup**. `context: fork` runs a Skill itself as a forked subagent, with `agent` naming the type and `background` defaulting to true.
- **A plugin answers how many, not which.** Skills, subagents, hooks and MCP servers all work standalone; package when **several ship and update together**, or when you need **versioned releases**. A **marketplace** is a `.claude-plugin/marketplace.json` **catalogue, not a store**, and a marketplace **your own organisation publishes is third-party**. What a plugin runs, **it runs as you**.
- **An enabled plugin costs context in every session**, because each self-invocable component's **name and description sit in context on every turn** whether or not anything runs, while bodies still load on use.
- **Three install scopes**: **user** (every project on this computer), **project** (everyone in the repository, via the committed settings file), **local** (this repository, you only). **Enabling is not installing**: a colleague's clone has it enabled and **still installs it themselves**. A plugin must be present in **settings, on disk under `~/.claude/plugins/`, and in the session**; **cloud sessions do not load local plugins**, and `--plugin-dir` loads one straight from a folder during development.
- **Authoring and packaging accept different field sets.** Claude Code takes **every** frontmatter field and **ignores an unknown one silently**. The claude.ai upload, the Skills API and `package_skill.py` accept only **six**: **`name`, `description`, `license`, `compatibility`, `metadata`, `allowed-tools`**, and an extra field is a **hard error, not an ignored one**. Claude Code-only body features do not function on those paths even when the frontmatter validates.

## Endnotes for this chapter

1. Skill frontmatter as YAML between `---` markers with the instructions as Markdown after it, and the field reference including `name`, `description`, `when_to_use`, `argument-hint`, `arguments`, `disable-model-invocation`, `user-invocable`, `allowed-tools`, `disallowed-tools`, `model`, `effort`, `context`, `agent`, `background`, `hooks` and `paths`; an unrecognised field being ignored without an error being reported; the combined `description` and `when_to_use` text being truncated at 1,536 characters in the skill listing, with the guidance to put the key use case first; command files in `.claude/commands/` accepting the same fields except `name` and `paths`; a skill's command name coming from the frontmatter `name` or the directory name; both the user and Claude being able to invoke a skill by default, with `disable-model-invocation: true` preventing Claude from loading it automatically, keeping its description out of context, and also preventing the skill from being preloaded into subagents, and `user-invocable: false` hiding it from the `/` menu while leaving the description in context, illustrated by a deploy workflow and a legacy-system-context skill respectively; the rendered `SKILL.md` entering the conversation as a single message and staying across later turns, with Claude Code not re-reading the skill file on later turns and the instruction to write standing instructions rather than one-time steps; auto-compaction re-attaching the most recent invocation of each skill after a summary, keeping the first 5,000 tokens of each against a combined 25,000-token budget filled from the most recently invoked so older skills can be dropped; `allowed-tools` granting permission only for the turn that invokes the skill, clearing on the next message, not restricting which tools are available, and allow rules in permission settings being the way to pre-approve for a whole session; `disallowed-tools` removing tools from the available pool while the skill is active; `context: fork` running the skill in a forked subagent with `agent` selecting the subagent type and `background` defaulting to true; and subagents with preloaded skills receiving the full skill content injected at startup rather than only the description. Anthropic, *Extend Claude with skills* (Claude Code Docs, accessed 2026-11-30), [https://code.claude.com/docs/en/skills](https://code.claude.com/docs/en/skills)

2. A plugin as a directory of skills, agents, hooks, MCP servers or other components that Claude Code installs and loads as one unit, with a manifest at `.claude-plugin/plugin.json`; the component types a plugin can hold, including a hooks module written as JavaScript functions, a plugin holding one being called a mod; skills, subagents, hooks and MCP servers all working on their own without a plugin, a skill in `~/.claude/skills/` being available in every project on the machine, and a plugin being the right tool when several components are wanted as one unit, to install a setup someone else built with one command and updates from its marketplace, or to publish versioned releases; an enabled plugin being part of every session rather than only the sessions where it is used, with the name and description of each self-invocable skill, agent and command in context on every turn, counting toward usage even where nothing from the plugin runs, while the full text of a skill or agent loads only when used, its MCP servers running alongside each session and its hooks firing at their events, and what the plugin runs running with the user's privileges; a marketplace being a repository or directory with a `.claude-plugin/marketplace.json` file listing plugins and where to fetch each, described as a catalog rather than a hosted store, added once and then installed from by qualified name such as `commit-commands@claude-plugins-official`; the three marketplace tiers of official, community and third-party, with a marketplace published by the reader's own organisation being third-party; the three install scopes of user, project and local, project scope operating through the committed `.claude/settings.json` with each collaborator still installing the plugin on their own machine; the three layers of settings, disk at `~/.claude/plugins/`, and session, with plugins loading at startup or on reload; a cloud session including one at claude.ai/code not loading the plugins in local settings; and `--plugin-dir` loading a plugin straight from its folder during development. Anthropic, *Plugins overview* (Claude Code Docs, accessed 2026-11-30), [https://code.claude.com/docs/en/plugins](https://code.claude.com/docs/en/plugins)

3. `.claude/rules/` holding modular instruction files scoped by a `paths` glob so they load only when Claude reads matching files, and CLAUDE.md files loading at the start of every session as context rather than enforced configuration. Anthropic, *How Claude remembers your project* (Claude Code Docs, accessed 2026-11-30), [https://code.claude.com/docs/en/memory](https://code.claude.com/docs/en/memory)

4. Subagents running in their own context window with their own tool access, defined as files in `.claude/agents/` for a project or `~/.claude/agents/` for every project on a machine, and preserving the main conversation's context by keeping exploration out of it. Anthropic, *Create custom subagents* (Claude Code Docs, accessed 2026-11-30), [https://code.claude.com/docs/en/sub-agents](https://code.claude.com/docs/en/sub-agents)

5. The hook lifecycle events, including `SessionStart`, `Setup`, `UserPromptSubmit`, `PreToolUse`, `PostToolUse`, `PostToolUseFailure`, `SubagentStart`, `SubagentStop`, `PreCompact`, `PostCompact`, `Stop` and `SessionEnd`; the configuration locations and what each reaches, with `~/.claude/settings.json` covering all the user's projects while staying local to their machine and not shared, `.claude/settings.json` covering a single project and being committable, and skill and agent frontmatter as further locations; cloud sessions not reading the local `~/.claude/settings.json`; a hook exiting 2 being a blocking error with Claude Code refusing the tool call the hook was checking on `PreToolUse` while the error is non-blocking on other events, any other failure being non-blocking unless the hook sets `onFailure: "block"`; the `once` option removing a hook after its first successful run, a run that fails, blocks with exit code 2 or times out leaving it in place, and the option being honored only for hooks declared in skill frontmatter and ignored in settings files and agent frontmatter; and `disableAllHooks` disabling all hooks with no way to disable an individual hook while keeping it in the configuration. Anthropic, *Hooks reference* (Claude Code Docs, accessed 2026-11-30), [https://code.claude.com/docs/en/hooks](https://code.claude.com/docs/en/hooks)

6. The plugin manifest fields, including `name`, `version`, `description`, `author` as an object with a required `name`, `homepage`, `repository`, `license` as an SPDX identifier, `keywords`, and `engines` giving the Claude Code versions the plugin works on as a semver range under the `claude-code` key, together with the component path keys such as `skills` and `agents`. Anthropic, *Plugin manifest reference* (Claude Code Docs, accessed 2026-11-30), [https://code.claude.com/docs/en/plugins-reference](https://code.claude.com/docs/en/plugins-reference)

7. Claude Code accepting every skill frontmatter field at any level including plugin skills, while claude.ai skill uploads, the Skills API and packaging with `package_skill.py` from the anthropics/skills repository accept only the Agent Skills specification fields `name`, `description`, `license`, `compatibility`, `metadata` and `allowed-tools`; including any field the specification does not allow causing packaging or upload to fail with a hard error naming the unexpected key rather than ignoring the field; and Claude Code-only body features such as dynamic context injection not functioning in claude.ai chat or through the API. Anthropic, *Extend Claude with skills: using skill frontmatter outside Claude Code* (Claude Code Docs, accessed 2026-11-30), [https://code.claude.com/docs/en/skills](https://code.claude.com/docs/en/skills)

8. Creating a marketplace with a `.claude-plugin/marketplace.json` catalogue that lists each plugin and where to fetch it. Anthropic, *Create a marketplace* (Claude Code Docs, accessed 2026-11-30), [https://code.claude.com/docs/en/plugin-marketplaces](https://code.claude.com/docs/en/plugin-marketplaces)
