# HumaniseA

HumaniseA is a set of instructions that gets an AI assistant to write, or rewrite, text that doesn't read like AI. Before it starts, it checks Wikipedia's [Signs of AI writing](https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing) guide for new patterns. It then removes every known tell and keeps your facts unchanged.

It works with Claude, ChatGPT, Gemini, Copilot and most other assistants.

## Watch

- [Part 1: 6 signs your writing sounds like AI](https://youtube.com/shorts/1BQ5NtifQZw) (54 seconds)
- [Part 2: How to use HumaniseA in ChatGPT, Gemini, Claude and Copilot](https://youtube.com/shorts/-xZDVH6VfbM) (60 seconds)

## Download

Get the latest files from the [Releases page](../../releases/latest):

- `HumaniseA.md` for any AI
- `HumaniseA.skill` for Claude

## Setting it up

**Claude.** Add `HumaniseA.skill` as a skill, if your plan allows custom skills. You can also paste the contents of `HumaniseA.md` into a project's instructions.

**ChatGPT.** Paste `HumaniseA.md` into a custom GPT's instructions, or into Settings, Personalisation, Custom instructions.

**Gemini.** Create a Gem and paste `HumaniseA.md` into its instructions.

**Copilot and others.** Paste `HumaniseA.md` at the start of a chat.

Then type `HumaniseA` followed by your text, or ask the AI to humanise something.

## What it does

1. Reads the latest version of Wikipedia's guide, if the AI can browse, and tells you what has changed since December 2026.
2. Rewrites your text without the patterns that give AI away. These include inflated significance ("a pivotal moment"), "not just X but Y" contrasts, groups of three, "serves as" where "is" would do, stock AI words such as delve, tapestry, showcase and leverage, em dashes, bold labels and chatbot sign-offs.
3. Keeps every fact, name and number. It asks you for missing details instead of inventing them.
4. Matches your spelling and, if you give it a sample, your own style.

## A fair warning

HumaniseA changes how your writing reads. It doesn't change whether AI was used. If your school, employer or publisher has rules about disclosing AI use, those rules still apply. HumaniseA isn't a tool for beating AI detectors.

## Credit

The patterns are summarised from Wikipedia's "Signs of AI writing", maintained by WikiProject AI Cleanup (Wikipedia text is available under CC BY-SA 4.0). HumaniseA was made by Crab4u. Share it freely, and suggest changes through Issues.
