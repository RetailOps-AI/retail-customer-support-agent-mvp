from langchain.tools import tool, ToolRuntime
from retail_customer_support_agent.clients.order_service_client import OrderClient
from retail_customer_support_agent.clients.shipment_service_client import ShipmentClient
import httpx
from retail_customer_support_agent.config import ORDER_SERVICE_URL, HTTP_TIMEOUT
from retail_customer_support_agent.security.customer_context import CustomerContext

orderclient = OrderClient(httpx.AsyncClient(base_url=ORDER_SERVICE_URL, timeout=HTTP_TIMEOUT))


@tool
async def get_order_details(
                    order_id: str,
                    runtime: ToolRuntime[CustomerContext]
    ) -> dict:
    """Retrieve details of a specific order belonging to the
    authenticated customer.

    Includes order status, order date, total amount,
    currency and order items.
    """
    access_token = runtime.context.access_token
    return await orderclient.get_order(order_id, access_token)

@tool
async def get_customer_details(
                        customer_id: str,
                        runtime: ToolRuntime[CustomerContext]
    ) -> dict:
    """Retrieve the authenticated customer's profile,
    including customer ID, name and registered email.
    """
    access_token = runtime.context.access_token
    customerId = runtime.context.customer_id
    return await orderclient.get_customer(customerId, access_token)

@tool
async def get_customer_orders(
                        customer_id: str,
                        runtime: ToolRuntime[CustomerContext]
    ) -> list[dict]:
    """Retrieve all orders belonging to the authenticated
    customer, sorted by newest order first.

    Use this tool when the customer asks about their orders,
    latest order, order history, or does not provide an order ID.
    """
    access_token = runtime.context.access_token
    customerId = runtime.context.customer_id
    return await orderclient.get_customer_orders(customerId, access_token)

@tool
async def get_order_items(
                    order_id: str,
                    runtime: ToolRuntime[CustomerContext]
    ) -> list[dict]:
    """Retrieve details of a specific order belonging to the
    authenticated customer.

    Includes order status, order date, total amount,
    currency and order items.
    """
    access_token = runtime.context.access_token
    return await orderclient.get_order_items(order_id, access_token)







    
