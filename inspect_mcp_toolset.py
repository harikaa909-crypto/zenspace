try:
    from google.adk.tools.mcp_tool.mcp_toolset import MCPToolset
    print("Imported MCPToolset successfully!")
    import inspect
    print("MCPToolset init signature:")
    print(inspect.signature(MCPToolset.__init__))
except Exception as e:
    print("Error importing MCPToolset:", e)

try:
    from google.adk.tools.mcp_tool.mcp_toolset import StdioServerParameters
    print("Imported StdioServerParameters successfully!")
except Exception as e:
    print("Error importing StdioServerParameters:", e)
