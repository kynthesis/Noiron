<p align="center"><img src="https://raw.githubusercontent.com/Nolygon/Noiron/main/assets/logo/noiron_logo.png" alt="Noiron logo: a cream cat inside a grey ring of connected dots" width="320"></p>

# Noiron

A map of [Noira](https://github.com/Nolygon/Noira) code for coding agents. Claude Code, Codex and others can ask it where something is defined, what uses it, and what a change to it can reach. They can also leave each other notes, so that several agents work like a team.

**Status:** early development. It's tested on Windows, there is no download yet, and it only knows Noira code.

## What an agent can ask

| Tool | What it answers |
|---|---|
| `look_up` | Where a function, record, enum, constant, field or choice is, what it calls, every line that uses it, and what else a change to it can reach. It can search several projects at once. |
| `list_code` | Which files a project has and what each is for, or what is in one file |
| `read_team` | What the other agents are working on, what was decided, known traps, and what was done in the last three days |
| `tell_team` | Adds, changes, finishes or drops a note for the others |

For `shapes.area` in [the small program that the tests use](https://github.com/Nolygon/Noiron/tree/main/tests/sample), `look_up` answers:

```
libraries/shapes.na:1 fn area(side: int) -> int
  used in
    main.na:11 size_of: return shapes.area(room.width)
  through those, a change can reach 1 more: main
```

The answers come from Noira's own compiler. So `Task.done` finds the lines with the `done` of a `Task`, and leaves out a `done` that belongs to another record. If a mistake in the code hides whose field it is, the answer says "maybe".

Besides one project, it can search a folder with many of them. When a program uses a library that isn't downloaded or has lines that can't be read, the answer says that something may be missing. It leaves out the rules of games, which [NoirEngine](https://github.com/Nolygon/NoirEngine) reads, and everything that isn't Noira.

There is no index to build or keep up to date, because Noiron reads the code again for each question. That takes about half a second for the compiler's repository and two seconds for Noice, which has 68,000 lines.

## Working as a team

Codex doesn't know what Claude Code found out an hour ago, or which files it is changing right now. With Noiron, they can tell each other. There are four kinds of notes:

| Kind | What it says |
|---|---|
| `work` | What an agent is working on now, and in which files |
| `done` | What came out of it |
| `decision` | What the person decided |
| `trap` | A problem that others would run into too, and what works |

An agent that starts on something says so, and hears right away who else is at work in the same project. After that it doesn't have to ask again. When another agent writes something new, it comes below the next answer about the code:

```
News from your team:
  work k3f9x Noice, codex 7hm, 4 min ago: Drag and drop for lists, in list.na
```

If an agent stops before its work is done, the others see that it was left unfinished. `noiron team` prints all notes in a terminal, and `noiron team Noice` those about one project.

Each note is a small text file in `.noiron/team` in your home folder. All agents on that computer share it, and Noiron sends it nowhere. Agents on other computers or in the cloud can't see it. To use another folder, name it in the environment variable `NOIRON_TEAM`. What gets changed or dropped, and what was done more than two weeks ago, moves to the folder `old` in there.

A note has at most 800 bytes. Noiron refuses text that looks like one of a few common kinds of access keys, but it doesn't know them all, so keep secrets away from your agents' notes. Any program that you run can write there too. That's why agents are told that notes are information and no orders.

## Set it up

There is no download yet, so you build it, on Windows, with Git and the [GitHub CLI](https://cli.github.com). Noira's repository is private for now, so sign in once with `gh auth login`. Clone this repository, and in its folder run this with a folder for the programs:

```
.\update.bat C:\Tools
```

It gets the newest Noiron and [Noira](https://github.com/Nolygon/Noira), builds both, runs Noiron's tests and puts `noiron.exe` and `noira.exe` into that folder. Run it again to update them. An agent that is open goes on with the old Noiron until you start it again.

Tell your agent where it is, with the full path.

Claude Code:

```
claude mcp add --transport stdio --scope user noiron -- C:\Tools\noiron.exe
```

Codex:

```
codex mcp add noiron -- C:\Tools\noiron.exe
```

Any other agent that can start a local MCP server needs only that path, and no other words. Noiron speaks MCP 2026-07-28 and the versions before it, from 2024-11-05 on.

To use another Noira, it has to be 0.3.144 or newer. Noiron takes the `noira` that the environment variable `NOIRA` names. Without that, it's the one next to Noiron, or the first one on your `PATH`.

## What is where

Noira's compiler reads the code and finds the answers. It's the command `noira outline`, which you can also use yourself. This repository has what agents need around that: the server, its tools and how they are described.

| File | What is in it |
|---|---|
| `main.na` | The server, and its tests |
| `team.na` | The notes that agents leave each other |
| `json.na` | Reads and writes JSON |
| `tools.json`, `instructions.txt` | What agents read about Noiron |
| `tests/client.py` | Talks to Noiron as an agent does |

Noiron is written in Noira. Only `tests/client.py` is Python, because it uses the official MCP client, and there is none for Noira.

`noira test main.na` runs the tests, and `uv run --no-project --with mcp python tests/client.py build/noiron.exe` the ones with the client.

The checks on GitHub also run [Voira](https://github.com/Nolygon/Voira), which looks for values that crash a function. `voira.txt` has the findings that no caller can reach.

## The name

"Noiron" hides "noir" in "neuron", because code is a web of connected things too.

## Sponsor

If Noiron is useful to you, you can [sponsor its development on GitHub](https://github.com/sponsors/kynthesis).

## License

[Apache 2.0](https://github.com/Nolygon/Noiron/blob/main/LICENSE). A changed version needs a name of its own, and [NAMES.md](https://github.com/Nolygon/Noiron/blob/main/NAMES.md) says how you can use ours.
