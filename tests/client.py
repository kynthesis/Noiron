"""Talks to Noiron with the official MCP client, which there is only for other languages than Noira.

    uv run --no-project --with mcp python tests/client.py build/noiron.exe
"""
import asyncio, json, os, pathlib, subprocess, sys, tempfile
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

noiron = str(pathlib.Path(sys.argv[1]).resolve())
sample = pathlib.Path(__file__).resolve().parent / "sample"
# A folder of its own, so that the tests never touch the notes of a real team.
notes = tempfile.TemporaryDirectory()
surroundings = {**os.environ, "NOIRON_TEAM": notes.name}

async def with_the_client():
    async with stdio_client(StdioServerParameters(command=noiron, cwd=sample, env=surroundings)) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            assert [tool.name for tool in (await session.list_tools()).tools] == ["look_up", "list_code", "read_team", "tell_team"]

            async def said(tool, **given):
                return (await session.call_tool(tool, given)).content[0].text

            area = await said("look_up", name="shapes.area")
            assert "main.na:11 size_of: return shapes.area(room.width)" in area, area
            assert "a change can reach 1 more: main" in area, area
            assert "main.na:6 main" in await said("look_up", name="Room.width", folders=[str(sample)])
            assert "libraries/shapes.na, 2 lines" in await said("list_code")
            assert "In square metres." in await said("list_code", path="main.na")
            assert "there is no folder nowhere" in await said("look_up", name="main", folders=["nowhere"])
            assert "one name" in await said("look_up", name="--help")

def without_a_handshake():
    """Since 2026-07-28 there is none. Several requests come at once here."""
    meta = {"io.modelcontextprotocol/protocolVersion": "2026-07-28", "io.modelcontextprotocol/clientCapabilities": {}}
    asks = [("server/discover", {}), ("tools/list", {}), ("tools/call", {"name": "look_up", "arguments": {"name": "size_of"}})] * 3
    lines = [json.dumps({"jsonrpc": "2.0", "id": i, "method": m, "params": {**p, "_meta": meta}}) for i, (m, p) in enumerate(asks)]
    out = subprocess.run([noiron], input="\n".join(lines) + "\n", capture_output=True, encoding="utf-8", cwd=sample, env=surroundings, timeout=60).stdout
    answers = [json.loads(line) for line in out.splitlines()]
    assert [answer["id"] for answer in answers] == list(range(9)), out
    assert all(answer["result"]["resultType"] == "complete" for answer in answers), out
    assert answers[0]["result"]["supportedVersions"] == ["2026-07-28"], out

class Agent:
    """One Noiron as an agent has it, with a name of its own."""
    def __init__(self, name):
        self.run = subprocess.Popen([noiron], stdin=subprocess.PIPE, stdout=subprocess.PIPE, encoding="utf-8", cwd=sample, env=surroundings)
        self.ask("initialize", protocolVersion="2025-06-18", clientInfo={"name": name, "version": "1"})

    def send(self, method, **params):
        self.run.stdin.write(json.dumps({"jsonrpc": "2.0", "id": 1, "method": method, "params": params}) + "\n")
        self.run.stdin.flush()

    def ask(self, method, **params):
        self.send(method, **params)
        return json.loads(self.run.stdout.readline())["result"]

    def call(self, tool, **given):
        return self.ask("tools/call", name=tool, arguments=given)["content"][0]["text"]

    def stop(self):
        self.run.stdin.close()
        assert self.run.wait(10) == 0

def as_a_team():
    codex, claude = Agent("codex-mcp-client"), Agent("claude-code")
    assert "no notes" in claude.call("read_team")
    note = codex.call("tell_team", kind="work", project="Noice", text="Chữ in lists, in list.na")[9:14]
    seen = claude.call("look_up", name="shapes.area")
    assert "main.na:11 size_of" in seen and "News from your team" in seen and f"work {note} Noice, codex " in seen and "Chữ" in seen, seen
    assert "News" not in claude.call("look_up", name="shapes.area")
    codex.stop()
    assert "went away" in claude.call("read_team")
    claude.call("tell_team", kind="done", note=note)
    assert "Done lately" in claude.call("read_team", project="noice")
    claude.stop()

def all_at_once(project):
    """Eight agents write 25 notes each at the same time and change them, and none may get lost or break."""
    agents = [Agent(f"agent{i}") for i in range(8)]
    for k in range(25):
        for i, agent in enumerate(agents):
            agent.send("tools/call", name="tell_team", arguments={"kind": "trap", "project": project, "text": f"trap {i}-{k} " + "x" * 200})
    answers = [json.loads(agent.run.stdout.readline())["result"] for _ in range(25) for agent in agents]
    assert not any(answer["isError"] for answer in answers), answers
    names = [answer["content"][0]["text"][9:14] for answer in answers]
    assert len(set(names)) == 200, sorted(names)
    # Everybody changes the same note.
    for k in range(25):
        for agent in agents:
            agent.send("tools/call", name="tell_team", arguments={"note": names[0], "text": f"changed {k}"})
    answers = [json.loads(agent.run.stdout.readline())["result"] for _ in range(25) for agent in agents]
    assert not any(answer["isError"] for answer in answers), answers
    for agent in agents:
        agent.stop()
    files = [file for file in pathlib.Path(notes.name).iterdir() if file.is_file()]
    texts = [file.read_text(encoding="utf-8") for file in files]
    assert sum("trap " in text and project in text for text in texts) == 199 and sum("changed" in text and project in text for text in texts) == 1, len(files)
    assert all(file.suffix == ".txt" for file in files), files

asyncio.run(with_the_client())
without_a_handshake()
as_a_team()
for i in range(5):
    all_at_once(f"Rush{i}")
print("all well")
