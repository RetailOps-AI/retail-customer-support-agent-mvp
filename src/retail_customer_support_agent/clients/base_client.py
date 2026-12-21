import httpx

class BaseClient:
    def __init__(self, client: httpx.AsyncClient):
        self.client = client

    async def request(self, 
                      method: str, 
                      path: str, 
                      access_token: str,
                      **kwargs):
        
        headers = dict(kwargs.pop("headers", {}) or {})
        headers["Authorization"] = f"Bearer {access_token}"


        response = await self.client.request(
            method=method,
            url=path,
            headers=headers,
            **kwargs
        )

        response.raise_for_status()
        return response.json()

