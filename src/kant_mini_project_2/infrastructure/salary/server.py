from fastmcp import FastMCP

from kant_mini_project_2.domain.salary import check_salary

mcp = FastMCP("HRStreamServer")
mcp.tool()(check_salary)

if __name__ == "__main__":
    mcp.run(transport="streamable-http", host="127.0.0.1", port=8001)
