# One project, one PM: how I use Orca to manage several AI agents

English | [繁體中文](field-note.zh-TW.md)

Min-Kuan Chen · 2026-12-24, revised 2026-12-27

I work on several projects at once, each of which may have several AI agent sessions, and my attention kept getting split. I now use [Orca](https://github.com/stablyai/orca) to give each project one PM bot. I talk only to the PM, and the PM assigns work, manages the sessions and brings the results together. The cost is more LLM calls and more tokens.

[![Video thumbnail, in Traditional Chinese and English: a diagram with "Me" at the top, three PM bots for projects A, B and C below, and two agent windows under each bot. Caption: "My setup: one project, one PM bot."](https://i.ytimg.com/vi/VuwCp-BazBs/maxresdefault.jpg)](https://youtu.be/VuwCp-BazBs)

*[Watch the demo video on YouTube](https://youtu.be/VuwCp-BazBs)*

## The problem

I used to keep one VS Code window or terminal per project/repo, which meant one chat session with an AI agent. But I also opened separate sessions in the same repo for different tasks: one per feature or branch, or one just to ask about the architecture. As the sessions multiplied and time passed, I forgot how they were related and why I had opened them.

With several projects in progress, I was also constantly switching windows. I had to keep track of which session had finished and was waiting for my reply, and I could only find out by switching to it. My attention was fragmented, and I was always context switching.

## Two ways to use Orca

**Run in parallel, then pick one.** As far as I know, people have used Orca to run AI agents such as Claude Code, Codex and Grok in parallel. To design a UI in HTML, for example, Orca runs 3 workers in parallel and the developer picks the best result.

**One project, one PM.** That is a valid use, but what I wanted was a bot that manages one project/repo for me: a PM who assigns the work, with each assigned task getting its own session. I give instructions, get information and collect results through the PM.

When a worker is blocked, it reports to the PM, who summarizes the issue, asks me for a decision and passes it back to the worker. [Meet Orca](https://minkuanishere.github.io/orca-pm-kit/skills/orca-pm-setup/assets/pages/orca-intro.html#en-blocked) shows this flow step by step.

To set up a PM like this, install the [setup skill](../README.md#install) and say one sentence to your bot.

## Strengths

- **I don't manage sessions myself.** Each assigned task has its own session, and the PM manages them.
- **Each project has one point of contact.** I only need to talk to the PM, and that lets me manage several projects at once.
- **I can keep using the agent services I already subscribe to.** Orca supports Claude Code, Codex, Grok, Gemini and other agents ([supported agents](https://orca.dev/docs/agents/supported)), and they [use the subscriptions and keys you already have](https://orca.dev/docs/migrate-from-conductor).

## Costs and limits

- **It uses more tokens.** A PM that manages sessions inevitably adds some AI agent/LLM calls, so token usage goes up quite a bit. I have not measured how much.
- **Orca is not an agent. It is an agent manager.** The agent framework still comes from the agent providers. Orca itself does not offer custom LLM endpoints; which models and endpoints you can use depends on the agent you run.
- **The PM may end up with too many sessions too.** On long-running work, I think the number of sessions a PM has to manage will also grow. That may become its own kind of session slop, and the sessions may need compacting from time to time.
- **The PM's instructions are not enough on their own.** Limits on important operations still need to be backed by underlying permissions and repository protection.

## Projects built with Orca

- **Page-Image RAG Lab** ([repo](https://github.com/MinKuanIsHere/page-image-rag-lab) · [demo](https://minkuanishere.github.io/page-image-rag-lab/)): compare text, image and mixed RAG side by side on uploaded documents.
- **Ontology RAG Lab** ([repo](https://github.com/MinKuanIsHere/ontology-rag-lab) · [demo](https://minkuanishere.github.io/ontology-rag-lab/results/explorer.html)): compare vector RAG, GraphRAG and an ontology-guided knowledge graph on news questions, and test which kinds of question need a graph.
- **CryptoCurrencyDataAPI** ([repo](https://github.com/MinKuanIsHere/CryptoCurrencyDataAPI) · [demo](https://minkuanishere.github.io/CryptoCurrencyDataAPI/dashboard.html)): live and historical crypto candlestick charts.
- **Prompt_for_portfolio** ([repo](https://github.com/MinKuanIsHere/Prompt_for_portfolio) · [demo](https://minkuanishere.github.io/Prompt_for_portfolio/)): risk questionnaire with an example asset allocation (illustrative, not investment advice).

I am currently using this kit's project PM role and skills in the two RAG labs. I completed the recent updates to the other two projects through their own Orca PM bots.

## Reflection

For a software engineer, writing code may no longer be the main task, though we still need to be able to read it.

Our strength is that we understand engineering, boundaries and acceptance criteria, all important parts of software engineering. We used to read about abstract architectures in textbooks and learn how programs work. Now, instead of writing code by hand, we need to learn to manage agents, so that they know how to verify their work and check it against the acceptance criteria.

## Background

- [Original playbook](https://minkuanishere.github.io/ai-field-notes/orca/playbook.html) (in Traditional Chinese): planning notes from beforehand, not a record of tested results. The login feature and other cases in it are fictional.
- Official Orca docs: [home](https://orca.dev/docs), [Bots](https://orca.dev/docs/bots), [Orchestration](https://orca.dev/docs/cli/orchestration), [parallel agents recipe](https://orca.dev/docs/recipes/parallel-agents)
