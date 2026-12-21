from langchain.tools import tool, ToolRuntime
from retail_customer_support_agent.clients.order_service_client import OrderClient
from retail_customer_support_agent.clients.shipment_service_client import ShipmentClient
import httpx
from retail_customer_support_agent.config import SHIPMENT_SERVICE_URL, HTTP_TIMEOUT
from retail_customer_support_agent.security.customer_context import CustomerContext

shipmentClient = ShipmentClient(httpx.AsyncClient(base_url=SHIPMENT_SERVICE_URL, timeout=HTTP_TIMEOUT))

@tool
async def get_shipment_details(
                    order_id: str,
                    runtime: ToolRuntime[CustomerContext]
    ) -> dict:
    """Retrieve shipment information for a specific order.

    Includes shipment status, carrier, tracking number,
    estimated delivery date, actual delivery date and
    delay reason.
    """
    access_token = runtime.context.access_token
    return await shipmentClient.get_shipment_by_order(order_id, access_token);