from pathlib import Path
import httpx
import traceback

from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse
from fastapi import Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi import Response

from pydantic import BaseModel


from retail_customer_support_agent.security.customer_context import CustomerContext
from retail_customer_support_agent.security.jwt_auth import get_current_customer

from retail_customer_support_agent.agents.customer_support_agent import invoke_agent
from retail_customer_support_agent.schemas.chat_schema import (
    ChatRequest,
    ChatResponse
)

app = FastAPI(title="RetailOps Customer Portal")


AUTH_SERVICE_URL = "http://127.0.0.1:8083"
ORDER_SERVICE_URL = "http://127.0.0.1:8081"

BASE_DIR = Path(__file__).resolve().parent

STATIC_DIR = BASE_DIR / "static"


app.mount(
    "/static",
    StaticFiles(directory=STATIC_DIR),
    name="static"
)

bearer_scheme = HTTPBearer(auto_error=False)

# Request DTOs

class RegisterRequest(BaseModel):
    name: str
    email: str
    username: str
    password: str


class LoginRequest(BaseModel):
    username: str
    password: str


# Homepage

@app.get("/")
async def home():

    return FileResponse(
        STATIC_DIR / "index.html"
    )


# Communicate with Auth Service
async def call_auth_service(
    endpoint: str,
    payload: dict
):

    try:

        async with httpx.AsyncClient(
            base_url=AUTH_SERVICE_URL,
            timeout=15.0
        ) as client:

            response = await client.post(
                endpoint,
                json=payload
            )

        if response.is_success:

            return JSONResponse(
                content=response.json(),
                status_code=response.status_code,
                headers={"Cache-Control": "no-store"}
            )

        error_messages = {
            400: "Invalid input details",
            401: "Invalid username or password",
            409: "Username or email already exists",
            503: "Service temporarily unavailable"
        }

        status = response.status_code

        if status >= 500:
            status = 503

        raise HTTPException(
            status_code=status,
            detail=error_messages.get(
                status,
                "Request failed"
            )
        )

    except httpx.RequestError:

        raise HTTPException(
            status_code=503,
            detail="Authentication service unavailable"
        )

    except ValueError:

        raise HTTPException(
            status_code=502,
            detail="Invalid response from Auth Service"
        )


# User registration

@app.post("/api/auth/register")
async def register(request: RegisterRequest):

    return await call_auth_service(
        "/api/v1/auth/register",
        request.model_dump()
    )


# User login

@app.post("/api/auth/login")
async def login(request: LoginRequest):

    return await call_auth_service(
        "/api/v1/auth/login",
        request.model_dump()
    )

@app.get("/api/v1/products")
async def get_products(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme)
):
    print("GET /api/products endpoint invoked")
    print("JWT available:", credentials is not None)
    if credentials is None:
        raise HTTPException(
            status_code=401,
            detail = "Authentication required",
            headers={"WWW-Authenticate": "Bearer"}
        )
    access_token = credentials.credentials
    try:
        async with httpx.AsyncClient(
            base_url=ORDER_SERVICE_URL,
            timeout=10.0
        ) as client:
            response = await client.get(
                "/api/v1/products",
                headers={
                    "Authorization": f"Bearer {access_token}"
                }
            )
            if response.status_code == 401:
                raise HTTPException(
                    status_code=401,
                    detail="Invalid or expired token",
                    headers={"WWW-Authenticate": "Bearer"}
                )
            if response.status_code == 403:
                raise HTTPException(
                    status_code=403,
                    detail="Access Denied"
                )
            if response.status_code >=500:
                raise HTTPException(
                    status_code=503,
                    detail = "Order Service unavailable"
                )
            if response.status_code != 200:
                raise HTTPException(
                    status_code=502,
                    detail="Unable to retrieve products"
                )
            
            products = response.json()
            if not isinstance(products, list):
                raise HTTPException(
                    status_code=502,
                    detail = "Invalid product response"
                )

            return JSONResponse(
                content = products,
                headers={"Cache-Control": "no-store"}
            )
    except httpx.RequestError:
        raise HTTPException(
            status_code=503,
            detail = "Order Service unavailable"
        )

    except ValueError:
        raise HTTPException(
            status_code=502,
            detail = "Invalid response from Order Service"
        )

@app.get("/api/v1/auth/me")
async def get_authenticated_customer(
     customer: CustomerContext = Depends(
         get_current_customer
     )   
):
    return JSONResponse(
        content={
            "userId": customer.user_id,
            "customerId": customer.customer_id,
            "username": customer.username,
            "role": customer.role
        },
        headers={"cache-control": "no-store"}
    )

@app.post(
    "/api/v1/chat",
    response_model=ChatResponse
)
async def chat(
    request: ChatRequest,
    response: Response,
    customer: CustomerContext = Depends(get_current_customer)
):
    try:

        answer = await invoke_agent(
            message = request.message,
            customer = customer
        )

        if not answer.strip():
            raise HTTPException(
                status_code=502,
                detail="Empty resposne from AI assistant"
            )

        response.headers["cache-control"] = "no-store"

        return ChatResponse(message = answer)
    
    except HTTPException:
        raise

    except Exception as exception:
        print(
            "Agent execution failed: ", type(exception).__name__
        )
        traceback.print_exc()

        raise HTTPException(
            status_code=502,
            detail = "Unable to process your enquiry"
        )


