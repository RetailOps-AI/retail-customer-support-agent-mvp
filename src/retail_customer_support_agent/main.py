import asyncio
import httpx
import json

from clients.order_service_client import OrderClient
from clients.shipment_service_client import ShipmentClient

from clients.config import ORDER_SERVICE_URL, SHIPMENT_SERVICE_URL, HTTP_TIMEOUT

async def main():

    async with (
        httpx.AsyncClient(
            base_url=ORDER_SERVICE_URL,
            timeout=HTTP_TIMEOUT
        ) as order_http_client,

        httpx.AsyncClient(
            base_url = SHIPMENT_SERVICE_URL,
            timeout = HTTP_TIMEOUT
        ) as shipment_http_client
    ):

        order_client = OrderClient(order_http_client)
        shipment_client = ShipmentClient(shipment_http_client)

        order = await order_client.get_order("ORD-101")

        shipment = await shipment_client.get_shipment_by_order("ORD-1001")

        print("Order details: ")
        print(json.dumps(order, indent=4))

        print("Shipment Details: ")
        print(json.dumps(shipment, indent=4))


if __name__ == "__main__":
    asyncio.run(main())