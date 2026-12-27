"""Talks to Noiron with the official MCP client, which there is only for other languages than Noira.

    uv run --no-project --with mcp python tests/client.py build/noiron.exe
"""
import asyncio, json, pathlib, subprocess, sys
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

noiron = str(pathlib.Path(sys.argv[1]).resolve())
sample = pathlib.Path(__file__).resolve().parent / "sample"

async def with_the_client():
    async with stdio_client(StdioServerParameters(command=noiron, cwd=sample)) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            assert [tool.name for tool in (await session.list_tools()).tools] == ["look_up", "list_code"]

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
    out = subprocess.run([noiron], input="\n".join(lines) + "\n", capture_output=True, encoding="utf-8", cwd=sample, timeout=60).stdout
    answers = [json.loads(line) for line in out.splitlines()]
    assert [answer["id"] for answer in answers] == list(range(9)), out
    assert all(answer["result"]["resultType"] == "complete" for answer in answers), out
    assert answers[0]["result"]["supportedVersions"] == ["2026-07-28"], out

asyncio.run(with_the_client())
without_a_handshake()
print("all well")
