import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from retail_customer_support_agent.config import (
    JWT_PUBLIC_KEY_PATH,
    JWT_ALGORITHM,
    JWT_ISSUER,
    JWT_AUDIENCE
)
from retail_customer_support_agent.security.customer_context import CustomerContext

bearer_scheme = HTTPBearer(auto_error=False)

PUBLIC_KEY = JWT_PUBLIC_KEY_PATH.read_text(encoding = "utf-8")

def unauthorized(message: str) -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail=message,
        headers={"WWW-Authenticate": "Bearer"}
    )

def validate_jwt(access_token: str) -> dict:
    try:
        payload = jwt.decode(
            access_token,
            PUBLIC_KEY,
            algorithms=[JWT_ALGORITHM],
            issuer=JWT_ISSUER,
            audience=JWT_AUDIENCE,
            options={
                "require": [
                    "exp",
                    "iss",
                    "aud",
                    "sub",
                    "customerId",
                    "username",
                    "role"
                ]
            }
        )
        return payload
    except jwt.ExpiredSignatureError:
        raise unauthorized("Access token has expired")

    except jwt.InvalidTokenError:
        raise unauthorized("Invalid access token")

def get_current_customer(
        credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme)
) -> CustomerContext:
    if credentials is None:
        raise unauthorized("Authentication required")

    access_token = credentials.credentials
    payload = validate_jwt(access_token)

    user_id = payload.get("sub")
    customer_id = payload.get("customerId")
    username = payload.get("username")
    role = payload.get("role")

    required_values = [
        user_id,
        customer_id,
        username,
        role
    ]

    if not all(
        isinstance(value, str) and value.strip()
        for value in required_values
    ):
        raise unauthorized("Invalid customer claims")

    if role != "CUSTOMER":
        raise HTTPException(
            status_code = status.HTTP_403_FORBIDDEN,
            detail = "Customer access required"
        )

    return CustomerContext(
        user_id = user_id,
        customer_id=customer_id,
        username=username,
        role=role,
        access_token=access_token
    )
