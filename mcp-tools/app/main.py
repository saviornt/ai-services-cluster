import os
import asyncio
from fastapi import FastAPI, HTTPException
from app.models import Tool, ToolExecutionRequest, ToolExecutionResponse
from app.logging import logger, log_error
from app.database import (
    init_database,
    close_database,
    load_tools,
    save_tool,
    load_tool,
    unload_tool,
)
from contextlib import asynccontextmanager

TESTING = os.getenv("TESTING") == "true"

# Global tool registry (populated from DB on startup)
TOOLS: dict[str, Tool] = {}


@asynccontextmanager
async def lifespan(app: FastAPI):
    if not TESTING:
        await init_database()
        global TOOLS
        TOOLS = {tool.name: tool for tool in await load_tools()}
        logger.info(f"Loaded {len(TOOLS)} tools from MongoDB")
    yield
    if not TESTING:
        await close_database()


app = FastAPI(title="MCP Tools Server", version="0.1.0", lifespan=lifespan)


@app.get("/")
async def root():
    return {"service": "MCP Tools", "status": "running", "tools_loaded": len(TOOLS)}


@app.get("/tools", response_model=list[Tool])
async def list_tools():
    return list(TOOLS.values())


@app.post("/install", status_code=201)
async def install_tool(tool: Tool):
    if tool.name in TOOLS:
        await log_error(
            message="Duplicate tool registration attempt",
            context={"tool_name": tool.name, "action": "install"},
        )
        raise HTTPException(
            status_code=400, detail=f"Tool '{tool.name}' already exists"
        )

    TOOLS[tool.name] = tool

    if not TESTING:
        success = await save_tool(tool)
        if not success:
            logger.warning(f"Failed to persist tool '{tool.name}' to database")

    logger.info(f"Tool '{tool.name}' installed successfully")
    return {"message": f"Tool '{tool.name}' installed successfully"}


@app.post("/execute", response_model=ToolExecutionResponse)
async def execute_tool(request: ToolExecutionRequest):
    if request.tool_name not in TOOLS:
        await log_error(
            message="Tool not found", context={"tool_name": request.tool_name}
        )
        return ToolExecutionResponse(
            success=False, error=f"Tool '{request.tool_name}' not found"
        )

    try:
        # === LOAD TOOL ===
        await load_tool(request.tool_name)

        # TODO: Real tool execution logic will go here
        result = f"Executed {request.tool_name} with parameters: {request.parameters}"

        # === Schedule unload after TTL (e.g. 5 minutes) ===
        async def delayed_unload():
            await asyncio.sleep(300)  # 5 minutes TTL
            await unload_tool(request.tool_name)

        asyncio.create_task(delayed_unload())

        return ToolExecutionResponse(success=True, result=result)

    except Exception as e:
        await log_error(
            message="Tool execution failed",
            exc=e,
            context={"tool_name": request.tool_name, "parameters": request.parameters},
        )
        return ToolExecutionResponse(success=False, error=str(e))


if __name__ == "__main__":
    import uvicorn
    from app.settings import settings

    uvicorn.run(app, host="0.0.0.0", port=int(settings.port))
