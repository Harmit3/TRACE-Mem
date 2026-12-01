"""One independent stdio MCP session, bound to a single local client credential."""
import asyncio
import json
from pathlib import Path
import sys
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

async def call(binding,name,args):
    entry=Path(__file__).resolve().with_name("serve_mcp.py")
    params=StdioServerParameters(command=sys.executable,args=["-I",str(entry),"--bridge",str(binding)])
    async with stdio_client(params) as io, ClientSession(*io) as session:
        await session.initialize()
        r=await session.call_tool("memory_"+name,args)
        if r.isError:
            raise ValueError("Shared MCP call failed")
        return r.structuredContent

if __name__=="__main__":
    print(json.dumps(asyncio.run(call(Path(sys.argv[1]),sys.argv[2],json.loads(sys.argv[3])))))
