---
id: 3ZMdze0=
type: requirement
parents:
- rHhc78c=
---
# Explain how specspec works part by part: the graph, the guide and the command

The README section How specspec works explains specspec through its parts and names each with the place where it lives: the graph in `.specspec/`, the guide in the agent's instructions file and the `specspec` command on the owner's machine. Each part keeps its one name, and every paragraph starts with the part it describes, so a reader knows at each sentence which part is meant. A file tree of a project shows node files with their parents and one source link, beside the guide and the owner's own files.

The graph paragraph says that node files name their parents and implementation nodes their sources, so every linked line leads up to the manifesto and every node leads down to files. The guide paragraph says what the guide explains to the agent: the graph and the ways of working with the owner, from planning in tandem to planning by itself as it builds, where the graph documents what the agent concluded. The command paragraph says who runs the command and what `diff` and `check --sources` report. A closing paragraph says what `init` creates, that it adds the guide to the agent instructions a project already has, and that the owner's own files stay as they are.

The section is short: the tree and one brief paragraph each for the graph, the guide, the command and `init`. How the instructions files are chosen and linked is explained by `specspec guide --help`.
