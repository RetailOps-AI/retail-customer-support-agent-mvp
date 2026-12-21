from retail_customer_support_agent.clients.base_client import BaseClient

class ShipmentClient(BaseClient):

    # Get shipment by orderId
    async def get_shipment_by_order(self, 
                                    order_id: str,
                                    access_token: str
    ) -> dict:
        return await self.request(
            "GET",
            f"/api/v1/shipments/orders/{order_id}",
            access_token
        )

    # Get shipment by shipment Id
    async def get_shipment(self, shipment_id: str, access_token: str) -> dict:
        return await self.request(
            "GET",
            f"api/v1/shipments/{shipment_id}",
            access_token
        )

    # Create shipment
    async def create_shipment(self, payload: dict, access_token: str) -> dict:
        return await self.request(
            "POST",
            "/api/v1/shipments",
            json=payload,
            access_token=access_token
        )

    # Update shipment status
    async def update_shipment_status(self, shipment_id: str, 
                                     payload: dict,
                                     access_token: str
    ) -> dict:
        return await self.request(
            "PATCH",
            f"/api/v1/shipments/{shipment_id}/status",
            json=payload,
            access_token=access_token
        )

    
    