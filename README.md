<p align="center"><img src="https://raw.githubusercontent.com/Noiraverse/Noiron/main/assets/logo/noiron_logo.png" alt="Noiron logo: a cream cat inside a grey ring of connected dots" width="320"></p>

# Noiron

A map of [Noira](https://github.com/Noiraverse/Noira) code for coding agents. Claude Code, Codex and others can ask it where something is defined, what uses it, and what a change to it can reach.

**Status:** early development. It's tested on Windows, there is no download yet, and it only knows Noira code.

## What an agent can ask

| Tool | What it answers |
|---|---|
| `look_up` | Where a function, record, enum, constant, field or choice is, what it calls, every line that uses it, and what else a change to it can reach. It can search several projects at once. |
| `list_code` | Which files a project has and what each is for, or what is in one file |

For `shapes.area` in [the small program that the tests use](https://github.com/Noiraverse/Noiron/tree/main/tests/sample), `look_up` answers:

```
libraries/shapes.na:1 fn area(side: int) -> int
  used in
    main.na:11 size_of: return shapes.area(room.width)
  through those, a change can reach 1 more: main
```

The answers come from Noira's own compiler. So `Task.done` finds the lines with the `done` of a `Task`, and leaves out a `done` that belongs to another record. If a mistake in the code hides whose field it is, the answer says "maybe".

There is no index to build or keep up to date, because Noiron reads the code again for each question. That takes about half a second for the compiler's repository and two seconds for Noice, which has 68,000 lines.

## Set it up

You need Noira 0.3.144 or newer. The last release is older, so build Noira yourself for now: clone [its repository](https://github.com/Noiraverse/Noira), run `bootstrap.bat` there, and copy `build\bootstrap\stage2.exe` as `noira.exe` into a folder on your `PATH`.

Then build Noiron in this folder:

```
mkdir build
noira build main.na --out build/noiron.exe
```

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

Noiron takes the `noira` that the environment variable `NOIRA` names. Without that, it's the one next to Noiron, or the first one on your `PATH`.

## What is where

Noira's compiler reads the code and finds the answers. It's the command `noira outline`, which you can also use yourself. This repository has what agents need around that: the server, its tools and how they are described.

| File | What is in it |
|---|---|
| `main.na` | The server, and its tests |
| `json.na` | Reads and writes JSON |
| `tools.json`, `instructions.txt` | What agents read about Noiron |
| `tests/client.py` | Talks to Noiron as an agent does |

Noiron is written in Noira. Only `tests/client.py` is Python, because it uses the official MCP client, and there is none for Noira.

`noira test main.na` runs the tests, and `uv run --no-project --with mcp python tests/client.py build/noiron.exe` the ones with the client.

## The name

"Noiron" hides "noir" in "neuron", because code is a web of connected things too.

## Sponsor

If Noiron is useful to you, you can [sponsor its development on GitHub](https://github.com/sponsors/kynthesis).

## License

[Apache 2.0](https://github.com/Noiraverse/Noiron/blob/main/LICENSE)
