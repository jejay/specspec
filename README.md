<p>
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/jejay/specspec/main/branding/specspec-logo-tagline-dark.png">
    <img src="https://raw.githubusercontent.com/jejay/specspec/main/branding/specspec-logo-tagline-light.png" alt="specspec — Specification is on the spectrum now" width="482" align="middle">
  </picture>
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/jejay/specspec/main/docs/images/why-how-dark.svg">
    <img src="https://raw.githubusercontent.com/jejay/specspec/main/docs/images/why-how-light.svg" alt="A small graph without text runs from a ring on the left through rounded cards to squares on the right, above a color band labeled why at its left end and how at its right end. Heavier lines trace one square back through its cards to the ring." width="315" align="middle">
  </picture>
</p>

# The Missing *Why* in Your Specification

specspec organizes a **specification** as a **spectrum** from intentions to conclusions for human-agentic co-work. A specspec graph starts with the core idea, the manifesto, and connects it all the way to the artifacts (lines of code, paragraphs in a book, graphics in a presentation, etc.) realizing it. 

This enables you to
  * decide at which level of abstraction and depth you want to delegate for any part of the specification,
  * break out of *local specification optima* or *specification monkey patching* and instead zoom to the correct abstraction level,
  * estimate the consequences of changing the specification quickly,
  * track the history of your intentions,
  * save tokens by having your agent easily understand the consequences of changing the specification.


<p align="center">
  <a href="#what-you-work-with-the-graph-in-vs-code-and-in-a-desktop-app"><img src="https://raw.githubusercontent.com/jejay/specspec/main/docs/images/editor-vscode-small.png" alt="The specspec graph in VS Code, seen from far above." width="50%"></a>
  <a href="#what-you-work-with-the-graph-in-vs-code-and-in-a-desktop-app"><img src="https://raw.githubusercontent.com/jejay/specspec/main/docs/images/editor-desktop-small.png" alt="The specspec desktop app comparing two revisions of a graph." width="48.4%"></a>
</p>

- [How specspec works](#how-specspec-works)
- [Quick start](#quick-start)
- The idea: [the problem](#the-problem-your-intent-and-the-agents-suggestions-merge-into-one-plan),
  [the graph](#the-specification-is-a-graph-from-intention-to-conclusion),
  [your depth](#you-choose-how-deep-you-go-in-each-part-of-the-graph),
  [replacing a conclusion](#replacing-a-conclusion-keeps-the-intention-it-was-drawn-from)
- In practice: [the editors](#what-you-work-with-the-graph-in-vs-code-and-in-a-desktop-app),
  [working with your agent](#how-you-and-your-agent-work-on-the-graph),
  [installing the editors](#install-the-graph-editors),
  [the command line](#the-command-line-your-agent-uses)
- [Example](#example-a-planning-app-that-changed-direction-twice),
  [status and limits](#status-and-limits), [guides](#guides)

## How specspec works

With specspec, your specification is a graph of Markdown files in the folder
`.specspec/` of your repository. Your coding agent follows a guide in `AGENTS.md` and
works on the graph through the `specspec` command. A project then looks like this:

```text
your-project/
├── .specspec/         the graph: one Markdown file per node
│   ├── TZ971GA=.md    manifesto: what the project is for
│   ├── rrvyriU=.md    requirement: parents TZ971GA=
│   ├── k3Ui0aQ=.md    requirement: parents rrvyriU=
│   └── Wm3ZtC8=.md    implementation: parents k3Ui0aQ=, sources timeline.ts 12–80
├── AGENTS.md          the guide: instructions for your coding agent
└── …                  your own files, as they are
```

The graph consists of the files in `.specspec/` alone. Each node file names its
`parents`, the nodes it is concluded from, in a few lines of YAML above its Markdown
text. An implementation node also names `sources`, the files or line ranges that realize
its parents. So every linked line of your product leads up to the manifesto, and every
node leads down to the files beneath it.

The guide explains the graph to your agent, and how to work on it with you. You can plan
in tandem: you and the agent talk a change through, and nothing is written until you ask
for it. Or you only say what to build, and the agent plans in the graph by itself as it
builds, so the graph documents what it concluded.

The `specspec` command is installed once on your machine. Your agent reads and edits the
graph through it, and the [graph editors](#install-the-graph-editors), where you read
and edit the graph yourself, run it too. `specspec diff` lists the nodes that two commits
differ in, and `specspec check --sources` fails when a node has no path to the manifesto,
a linked file is gone or a linked line range was edited.

`specspec init` creates `.specspec/` with the manifesto and adds the guide to your
`AGENTS.md` or `CLAUDE.md`, or to a new `AGENTS.md`. It sets up Git if the project has
no repository yet. Your own files stay as they are, and `specspec` never stages or
commits.

## Quick start

You need Python 3.11+ and Git. Install the command-line tool from
[PyPI](https://pypi.org/project/specspec/) and describe your project in a sentence or
two:

```sh
uv tool install specspec    # or: pipx install specspec
cd your-project
specspec init -m "# Help a small team agree on a plan" -m "Everyone sees the same dates and why they moved."
```

Then start your coding agent in the project and tell it what you want, as you would
anyway. Any agent that can run shell commands works.

You can leave it at that. When you want more control, open the graph in
[a graph editor](#install-the-graph-editors): look at it from as far above as you like,
open the nodes the agent pointed you to, change a node or replace a conclusion, and
tell the agent to carry on. The rest of this page explains what you are looking at.

## The problem: your intent and the agent's suggestions merge into one plan

When you build with a coding agent, much of the specification gets written in
conversation. You describe a goal, the agent proposes a way to reach it, you agree,
and it builds. A few rounds later, what you wanted and what the agent suggested have
merged into one plan. Some details are there because you need them, others because
they were the first idea that worked, and the plan reads the same either way.

That matters once you want to try something else. With an agent, rebuilding an app's
data model or rewriting a chapter takes minutes. But the agent treats whatever is in the
plan as settled, your goals and its own earlier suggestions alike. Say you want to get
from A to B. The agent asks whether by car or by train, and you say car, that is
probably faster. Then it turns out that only railway tracks lead to B, and the agent
starts mounting rail wheels on your car. The car is in the plan, after all.

specspec tracks this missing *why*. "Go by car" is a node beneath "Get from A to B", the
intention it was concluded from. When the car stops fitting, you and your agent look one
node up, where the train is another conclusion, and you see what hung on the car and has
to be looked at again.

You also choose how much you settle yourself: decide between car and train and leave the
route to the agent, or say only where you want to go. What the agent concludes is a node
beneath your intention, where you can read and replace it.

## The specification is a graph from intention to conclusion

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/jejay/specspec/main/docs/images/spectrum-dark.svg">
  <img src="https://raw.githubusercontent.com/jejay/specspec/main/docs/images/spectrum-light.svg" alt="A specspec graph for a planning app in five levels. The manifesto, Help a small team agree on a plan, leads to two requirements, and three more requirements are conclusions drawn from those. Two of the three lead straight to implementation nodes that point to source lines; the third is refined by two more requirements first. A color band underneath runs from intention to conclusion.">
</picture>

Every node is a short Markdown file in `.specspec/`. The root is the *manifesto*: what
the project is for. Every other node names its parents and is a *conclusion* drawn from
them: it refines them or settles a way to achieve them. The parents are the node's
*intentions*. *Implementation* nodes at the outer edge explain how the artifacts realize
a requirement and link to the files involved: to line ranges in text such as code or a
manuscript, or to whole files such as images, slide decks or video.

The product can be software, a book, a report, a slide deck or a video. The examples on
this page come from a small planning app; a graph for a book has the same shape, with
chapters where the app has code.

Intention and conclusion are the two ends of a link, not two kinds of node. "Make timing
easy to read" is a conclusion from the manifesto, and it is the intention behind "Show
tasks on a weekday timeline". Every node between the manifesto and the artifacts is both.
Near the manifesto a node is mostly intention: what you want and why, with much hanging
on it. Further out it is mostly conclusion: how it gets done. That range is the
spectrum, and a node's place on it follows from its position in the graph. Branches go
as deep as they need to.

A conclusion is one valid conclusion. It rests on reasoning, some of it written in the
node and some of it not, and a different one could be drawn from the same intentions.
That holds at every depth, also for what you want: when your goals move, you change a
node near the root. How firmly a node holds is yours to know, and the graph has no mark
for it. For a Python library the language belongs in the manifesto. For an app where you
have no preference, it is a conclusion far down that your agent draws.

One conclusion can serve several intentions, which makes the graph a directed acyclic
graph rather than a tree. In the file, that is simply a second parent:

```markdown
---
id: OHYE-rI=
type: requirement
parents:
- rrvyriU=
- ABOH2aU=
---
# Highlight what moved since the last version

Compare the plan with the previous commit and mark changed dates.
```

## You choose how deep you go in each part of the graph

The graph runs from intention to conclusion, so every depth is a place where you can
stop. You can write only the manifesto and let the agent draw everything below it. You
can pin one branch down conclusion by conclusion, as far as the artifacts. Reading works the
same way: skim the top two levels of what the agent drew, or follow one branch node by
node until you understand every step in it. Past the point where you stop, the agent
concludes on its own and records its conclusions as nodes like any other.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/jejay/specspec/main/docs/images/direct-dark.svg">
  <img src="https://raw.githubusercontent.com/jejay/specspec/main/docs/images/direct-light.svg" alt="The same planning graph with two shaded areas. The darker one marks where you started: the manifesto and the two requirements beneath it. The lighter one marks where you went deeper since: the timeline down to its code, and the node that highlights moved dates. The rest, including the whole branch about proposing changes, is left to the agent.">
</picture>

In this example you started with the goal and the two things the team wants, and the
agent drew the rest. Later the timeline turned out to matter, so you took that branch
over, down to the code, and decided yourself that moved dates get highlighted. How
proposals work is still the agent's part: a JSON file in the repository, pull requests
and a schema check. You have never read that branch closely, and it is there whenever
you want to.

The depths you can choose form one range. At one end you work hands-on and make every
decision yourself. At the other the agent makes them for you, as in vibe coding. With specspec you pick a point on it for
each part of a project and move it as the project goes on: go deep where something
surprised you, and step back where things have settled.

The graph editors are made for this. Zoomed out, you see the whole graph, colored by
distance from the manifesto if you like. Zoom into one branch and select a node, and
you read its text with its parents and children around it. The shaded areas in the
figure are yours alone; the graph holds the nodes on both sides of them.

## Replacing a conclusion keeps the intention it was drawn from

Every conclusion has a node of its own beneath its intention, and that keeps solutions
revisable. "Show tasks on a weekday timeline" is one way to make timing easy to read. If
a list of milestones works better, you replace that branch. The intention above it
stays, the new conclusion is written to serve it, and the conclusion next to it is
untouched.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/jejay/specspec/main/docs/images/revise-dark.svg">
  <img src="https://raw.githubusercontent.com/jejay/specspec/main/docs/images/revise-light.svg" alt="Replacing a conclusion. The intention Make timing easy to read is unchanged. The weekday timeline and its implementation are marked D for deleted and kept in Git history; a milestone list and its implementation are marked A for added. A second conclusion from the same intention, highlighting what moved, stays as it is.">
</picture>

The same works one level up. If timing turns out not to be the point, you replace "Make
timing easy to read". The manifesto stays, and your agent goes through everything that
hung beneath the old node. Replacing a node always leaves what is above it in force and
puts what is beneath it up for review.

## What you work with: the graph in VS Code and in a desktop app

As the owner you read and edit the graph in a graph editor: the VS Code extension or
the desktop app, which draw the same zoomable canvas.

<img src="https://raw.githubusercontent.com/jejay/specspec/main/docs/images/editor-vscode.png" alt="VS Code with the Explorer on the left, listing the Markdown node files in .specspec, and the specspec graph in an editor tab: about 280 nodes in columns, colored from purple to orange by their distance from the manifesto.">

This is specspec's own graph in VS Code from far above: about 280 nodes, colored by
their distance from the manifesto. The node files are in the Explorer on the left.

<img src="https://raw.githubusercontent.com/jejay/specspec/main/docs/images/editor-desktop.png" alt="The desktop app comparing two stages of the example planner. Deleted nodes are red with a D, added nodes are green with an A and unchanged nodes are gray, under a toolbar and a legend.">

The desktop app, closer in, compares two stages of the
[example planner](#example-a-planning-app-that-changed-direction-twice): nodes marked D
were deleted by the redirect, nodes marked A were added, and the gray ones stayed.
Selecting a node opens its text, parents and sources for editing.

## How you and your agent work on the graph

The guide that `init` adds sets out how the agent works with you:

1. You describe what you want. The agent first tells your intentions from the
   conclusions you have already drawn and says how it read you. It asks when it cannot
   tell whether something is fixed for you. It holds each conclusion against its
   intention, objects where one does not fit, also right beneath the manifesto, and
   suggests its own. The graph stays as it is while you talk. Skip this step when the
   request is clear.
2. When you ask for it, the agent writes the graph through the command line, building
   on any edits you made yourself. It completes the depth that building needs, fills
   gaps you evidently left to it and reports the intentions it read into your words, the
   conclusions it drew itself and its open questions. Whenever it talks about particular
   nodes, it leaves a *spotlight* on them, so the editor shows you which ones it means.
   Your edits and its changes go into two separate commits.
3. You review as much of it as you want in a graph editor. It marks nodes added,
   changed or deleted since the last commit and shows each change inside the node's
   text. Edit any node there, or select a few nodes and leave the agent a spotlight of
   your own. When you have edited nodes, the agent first tells you what it would split,
   move or reword, and whatever you do not accept stays as you wrote it.
4. The agent implements, after planning whatever the graph does not cover yet. Before
   it changes the product, it reads the node and every ancestor that justifies it. It
   keeps graph and product in sync: what it settles on the way becomes further
   conclusions, and implementation nodes link to the files. When it finds a contradiction, it builds a
   consistent part and reports the rest.
5. When you change your mind, you replace the node, at whatever depth, and the agent
   looks again at what hangs beneath it. The graph describes the current plan; Git keeps
   the earlier ones and the reasons they changed.

The goal is a graph precise enough that implementing it comes close to compiling it,
with little left for the agent to guess. Look hard where uncertainty and impact are
high, and decide when the graph is clear enough to be worth an implementation attempt.
Each attempt is evidence for the next revision. The
[agent guide](https://github.com/jejay/specspec/blob/main/src/specspec/templates/AGENTS.md)
is the file `init` adds.

## Install the graph editors

Both editors are downloads on the
[latest release](https://github.com/jejay/specspec/releases/latest), and both run the
`specspec` command you installed.

- **VS Code:** download `specspec-vscode-0.1.2.vsix` and run
  `code --install-extension specspec-vscode-0.1.2.vsix`, or use **Extensions → … →
  Install from VSIX…**. Then run **specspec: Open Graph** from the Command Palette.
- **Desktop app** for Windows and Linux: download the archive for your system, unpack
  it and start `specspec-desktop`. The Windows build is unsigned, so Windows may ask
  before its first start: **More info → Run anyway**. On macOS, use VS Code.

To build both editors from this repository instead, you need Node 22.12+ and npm 10+:

```sh
git clone https://github.com/jejay/specspec.git
cd specspec
npm ci
npm run package:vscode    # then: code --install-extension dist/specspec-vscode-0.1.2.vsix
npm run desktop           # or start the desktop app from source
```

The [editor guide](https://github.com/jejay/specspec/blob/main/vscode/README.md) covers
the canvas, reviewing changes, spotlights and settings.

## The command line your agent uses

Your agent works through the `specspec` command, and both editors run it for every read
and write. You can use it yourself. `init` prints the manifesto's ID, such as
`TZ971GA=`; IDs end in `=`, so copy them whole.

```sh
specspec query --max-distance 2                      # the top of the graph
specspec query ID --max-distance 0 --with-ancestors  # one node and everything that justifies it
specspec add --parent ID -m "# Make timing easy to read" -m "Everyone sees when each task happens."
specspec update ID --replace "old wording" "new wording"
specspec delete ID
specspec diff                                        # changes since the last commit
specspec check                                       # structural validation
```

Every command has `--help` with examples. If `specspec` isn't found, run
`uv tool update-shell` (or `pipx ensurepath`) and open a new terminal. Upgrade with
`uv tool upgrade specspec`, then run `specspec guide` in each project: it replaces the
guide an earlier release added to `AGENTS.md` or `CLAUDE.md` with the new one and leaves
the rest of the file as it is.

## Example: a planning app that changed direction twice

[`example/gantt`](https://github.com/jejay/specspec/blob/main/example/gantt/README.md)
is a small planning app built with specspec, with its own Git history. It changed
direction twice: from a portfolio tool for business projects, to a personal planner
with hand-picked dates, to a workshop planner that forecasts finish dates. Each
redirect deleted the conclusions that no longer applied and kept the intentions that
still did. From this repository, with the CLI installed:

```sh
python example/gantt/history/checkout.py    # clones it to ~/Projects/specspec-examples/gantt
```

Open the clone in either editor and compare `stage/01-code` with `stage/02-spec`, or
run `specspec diff stage/01-code stage/02-spec` inside it.

## Status and limits

specspec 0.1.2 is an early public release. The CLI is on PyPI, and the editors are
downloads on the GitHub release of the same version. Expect rough edges and changing
commands.

Everything runs on your machine. The graph is Markdown in your repository, and you
stage and commit it like any other file. `specspec check` confirms that the graph is
well formed: one manifesto, every node reachable from it, no cycles. Whether the
product does what the nodes describe is for you, your tests and your agent to judge.
Implementation nodes help by pointing at the exact files and lines, and
`specspec check --sources` flags linked lines that have changed and linked files that
have disappeared since they were linked.

specspec is developed with specspec. Its own graph is in
[`.specspec/`](https://github.com/jejay/specspec/tree/main/.specspec), and
[CONTRIBUTING](https://github.com/jejay/specspec/blob/main/CONTRIBUTING.md) explains how to work on it.

## Guides

- [Agent guide](https://github.com/jejay/specspec/blob/main/src/specspec/templates/AGENTS.md): the routine and rules your agent follows
- [Editor guide](https://github.com/jejay/specspec/blob/main/vscode/README.md): the VS Code extension and the desktop app
- [Contributing](https://github.com/jejay/specspec/blob/main/CONTRIBUTING.md): development setup, checks and releases
- [Changelog](https://github.com/jejay/specspec/blob/main/CHANGELOG.md)

specspec is [MIT licensed](https://github.com/jejay/specspec/blob/main/LICENSE).
