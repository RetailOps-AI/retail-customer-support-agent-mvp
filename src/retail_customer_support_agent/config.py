import os
from dotenv import load_dotenv
from pathlib import Path

load_dotenv()

ORDER_SERVICE_URL = os.getenv(
    "ORDER_SERVICE_URL",
    "http://localhost:8081"
)

SHIPMENT_SERVICE_URL = os.getenv(
    "SHIPMENT_SERVICE_URL",
    "http://localhost:8082"
)

HTTP_TIMEOUT = float(os.getenv("HTTP_TIMEOUT", "10"))

BASE_DIR = Path(__file__).resolve().parent
JWT_PUBLIC_KEY_PATH= BASE_DIR/"security"/"public.pem"
JWT_ALGORITHM="RS256"
JWT_ISSUER = "retail-auth-service"
JWT_AUDIENCE= "retail-customer-support-agent"