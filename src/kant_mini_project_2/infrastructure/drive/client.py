import asyncio
import os
from dotenv import load_dotenv
from fastmcp import Client
from fastmcp.client.auth import OAuth

class GoogleOAuth(OAuth):
    def _expected_issuer(self) -> str:
        issuer = super()._expected_issuer()

        if issuer == "https://accounts.google.com/":
            return "https://accounts.google.com"
        
        return issuer


def create_drive_client() -> Client:
    load_dotenv()
    auth = GoogleOAuth(
        client_id=os.environ["GOOGLE_CLIENT_ID"],
        client_secret=os.environ["GOOGLE_CLIENT_SECRET"],
        issuer="https://accounts.google.com",
        scopes=[
            "https://www.googleapis.com/auth/drive.readonly"
        ],
    )
    
    return Client(
        os.environ["GOOGLE_DRIVE_MCP_URL"],
        auth=auth,
        init_timeout=300,
    )
    
async def test_drive_connection() -> None:
    async with create_drive_client() as client:
        tools = await client.list_tools()
        
        print(f"Google Drive MCP 연결 성공 (도구 {len(tools)}개)")
        
        for tool in tools:
            print(f"-{tool.name}")
            
if __name__ == "__main__":
    asyncio.run(test_drive_connection())