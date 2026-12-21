from retail_customer_support_agent.clients.base_client import BaseClient

class OrderClient(BaseClient):

    # Get Order details
    async def get_order(
            self, 
            order_id: str,
            access_token: str
        ) -> dict:
        return await self.request(
            "GET",
            f"/api/v1/orders/{order_id}",
            access_token
        )

    # Get Order items by order

    # Get  Customer details
    async def get_customer(
            self, 
            customer_id: str,
            access_token: str
        ) -> dict:
        return await self.request(
            "GET",
            f"/api/v1/customers/{customer_id}",
            access_token
        )

    # Get orders items
    async def get_order_items(
            self, 
            order_id: str,
            access_token: str
        ) -> list:
        return await self.request(
            "GET",
            f"/api/v1/orders/{order_id}/items",
            access_token
        )

    # Get Customer orders
    async def get_customer_orders(self, customer_id: str, access_token: str) -> list:
        return await self.request(
            "GET",
            f"/api/v1/customers/{customer_id}/orders",
            access_token
        )

    # Create order
    async def create_order(self, payload: dict, access_token: str) -> dict:
        return await self.request(
            "POST",
            "/api/v1/orders",
            json=payload,
            access_token = access_token
        )

    async def update_order_status(self, order_id: str, 
                                  status:str, 
                                  expected_version: int,
                                  access_token: str
     ) -> dict:
        payload = {
            "status": status,
            "expectedVersion": expected_version
        }

        return await self.request(
            "PATCH",
            f"/api/v1/orders/{order_id}/status",
            json = payload,
            access_token=access_token
        )
    
