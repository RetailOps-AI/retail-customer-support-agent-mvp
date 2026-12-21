
# RetailOps – Agentic AI Customer Support

## Overview

RetailOps is an enterprise-oriented Agentic AI customer support application designed to automate ecommerce order, shipment and delivery enquiries through natural language conversations.
The application integrates an AI-powered chatbot with Spring Boot microservices, enabling authenticated customers to retrieve real-time information about their orders and shipments.
Unlike traditional rule-based chatbots, RetailOps uses LLM-driven tool selection and multi-step execution to retrieve relevant business information from backend services.
This repository represents the foundational Minimum Viable Product (MVP) of the RetailOps Agentic AI platform.

## Key Features

- AI-powered customer support chatbot
- User registration and authentication
- JWT-based authentication across microservices
- RSA public-key JWT validation
- Authenticated customer context injection
- Dynamic LLM-based tool selection
- Multi-step agentic tool execution
- Customer-specific order retrieval
- Real-time shipment and delivery enquiries
- Automatic order identification
- Asynchronous microservice communication
- Customer-level resource authorization
- Simple ecommerce frontend

## System Architecture

```mermaid
flowchart TD
    UI["Ecommerce Website<br/>HTML, CSS, JavaScript"]
    API["FastAPI<br/>Customer Support Service"]
    AUTH["Auth Service<br/>Spring Boot"]
    SECURITY["JWT Validation<br/>Customer Context"]
    AGENT["LangChain / LangGraph Agent"]
    LLM["Google Gemini LLM"]
    TOOLS["LangChain Tools"]
    CLIENTS["Asynchronous HTTPX Clients"]
    ORDER["Order Service<br/>Spring Boot WebFlux"]
    SHIPMENT["Shipment Service<br/>Spring Boot WebFlux"]
    AUTHDB[("Auth Database")]
    ORDERDB[("Order Database")]
    SHIPMENTDB[("Shipment Database")]

    UI -->|Registration / Login| API
    API -->|Authentication| AUTH
    AUTH --> AUTHDB

    UI -->|Chat Request + JWT| API
    API --> SECURITY
    SECURITY -->|Authenticated Context| AGENT
    AGENT <-->|Tool Selection and Results| LLM
    AGENT <--> TOOLS
    TOOLS --> CLIENTS

    CLIENTS -->|Bearer JWT| ORDER
    CLIENTS -->|Bearer JWT| SHIPMENT

    ORDER --> ORDERDB
    SHIPMENT --> SHIPMENTDB
    SHIPMENT -->|Order Ownership Verification| ORDER
```

## Technology Stack

| Component | Technology |
|---|---|
| AI Orchestration | LangGraph |
| Agent Framework | LangChain |
| Large Language Model | Google Gemini |
| AI Backend | FastAPI |
| Programming Language | Python |
| HTTP Communication | HTTPX |
| Enterprise Backend | Java, Spring Boot |
| Reactive Programming | Spring WebFlux |
| Database Connectivity | R2DBC |
| Database | PostgreSQL |
| Authentication | JWT, RS256 |
| Frontend | HTML, CSS, Bootstrap, JavaScript |
| Dependency Management | uv |
| Version Control | Git and GitHub |

## Microservices

RetailOps consists of four independently running backend services.

| Service | Port | Responsibility |
|---|---:|---|
| retail-auth-service | 8083 | User registration, login and JWT generation |
| retail-order-service | 8081 | Customer, product, order and order-item management |
| retail-shipment-service | 8082 | Shipment tracking and delivery management |
| retail-customer-support-agent-mvp | 8000 | Ecommerce frontend, AI agent and chatbot API |

The Java microservices are maintained in separate repositories.

## Agentic AI Capabilities

The AI agent can identify customer intent, select appropriate tools, execute multiple API calls and generate natural language responses based on actual backend data.

### Available Tools

| Tool | Responsibility |
|---|---|
| get_customer_orders | Retrieve authenticated customer's orders |
| get_order_details | Retrieve details of a specific order |
| get_order_items | Retrieve purchased products and quantities |
| get_shipment_details | Retrieve shipment status and delivery information |

### Supported Use Cases

#### Order Management Enquiries

- Retrieve all customer orders
- Identify the latest order
- Retrieve order status
- Retrieve purchased products
- Retrieve order amount
- Find orders by product name
- Filter orders by status

#### Shipment and Delivery Enquiries

- Track shipments
- Retrieve estimated delivery dates
- Retrieve tracking numbers
- Identify shipping carriers
- Retrieve shipment delay reasons
- Verify delivery status
- Retrieve actual delivery dates

## Example Agent Workflow

Customer question:

> When will my latest order arrive?

The agent can perform the following operations:

1. Identify the customer's intent.
2. Retrieve orders belonging to the authenticated customer.
3. Identify the most recent order.
4. Retrieve shipment details for that order.
5. Generate a customer-friendly response using actual shipment data.

The customer does not need to provide their customer ID or order ID when the relevant order can be identified automatically.

## Authentication and Security

The customer authenticates through the Retail Auth Service and receives a JWT signed using an RSA private key.

The frontend temporarily retains the JWT in JavaScript memory and attaches it to subsequent protected API requests.

FastAPI validates:

- JWT signature
- Token expiration
- Token issuer
- Token audience
- Required identity claims
- Customer role

The authenticated customer context is injected into LangChain tools using ToolRuntime.

Authentication credentials are not exposed as LLM-controlled tool parameters.

The downstream Order and Shipment Services independently validate the JWT and enforce resource-level authorization.

## Project Structure

```text
retail-customer-support-agent-mvp/
├── src/
│   └── retail_customer_support_agent/
│       ├── agents/
│       │   └── customer_support_agent.py
│       ├── clients/
│       │   ├── base_client.py
│       │   ├── order_service_client.py
│       │   └── shipment_service_client.py
│       ├── tools/
│       │   ├── order_tools.py
│       │   └── shipment_tools.py
│       ├── security/
│       │   ├── customer_context.py
│       │   └── jwt_auth.py
│       ├── schemas/
│       │   └── chat_schema.py
│       ├── static/
│       │   ├── index.html
│       │   ├── css/
│       │   │   └── styles.css
│       │   └── js/
│       │       ├── auth.js
│       │       ├── products.js
│       │       └── chatbot.js
│       ├── config.py
│       ├── main.py
│       └── web_app.py
├── .env.example
├── .gitignore
├── pyproject.toml
├── uv.lock
└── README.md
```

## Getting Started

### Prerequisites

- Python compatible with the project configuration
- uv package manager
- Java 21 or the version required by the Java microservices
- PostgreSQL
- Running Retail Auth Service
- Running Retail Order Service
- Running Retail Shipment Service
- Google Gemini API key

### 1. Clone the Repository

```bash
git clone https://github.com/MalathiBoggavarapu/retail-customer-support-agent-mvp.git

cd retail-customer-support-agent-mvp
```

### 2. Install Dependencies

```bash
uv sync
```

### 3. Configure Environment Variables

Create a local `.env` file using `.env.example` as a reference.

```env
GOOGLE_API_KEY=your_google_api_key
GEMINI_MODEL=gemini-3.5-flash-lite

ORDER_SERVICE_URL=http://localhost:8081
SHIPMENT_SERVICE_URL=http://localhost:8082
AUTH_SERVICE_URL=http://localhost:8083

HTTP_TIMEOUT=10
LANGSMITH_TRACING=false
```

Environment variable names should match the application configuration.

Never commit actual API keys or credentials.

### 4. Configure JWT Public Key

Copy the RSA public key corresponding to the Retail Auth Service signing key into:

```text
src/retail_customer_support_agent/security/public.pem
```

The private signing key must remain exclusively within the Auth Service.

### 5. Start the Backend Microservices

Start the Auth, Order and Shipment services on their configured ports.

Ensure PostgreSQL is running and the required databases and sample records have been created.

### 6. Start the AI Application

```bash
uv run uvicorn retail_customer_support_agent.web_app:app --app-dir src --reload --host 127.0.0.1 --port 8000
```

### 7. Access the Application

Ecommerce website:

```text
http://localhost:8000
```

Swagger API documentation:

```text
http://localhost:8000/docs
```

Register or sign in as a customer and open the AI chatbot to submit order and shipment enquiries.

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | / | Ecommerce homepage |
| POST | /api/auth/register | Register a customer |
| POST | /api/auth/login | Authenticate a customer |
| GET | /api/v1/auth/me | Retrieve authenticated customer context |
| GET | /api/v1/products | Retrieve product catalog |
| POST | /api/v1/chat | Process a customer support enquiry |

### Chat API Example

Endpoint:

```http
POST /api/v1/chat
Authorization: Bearer <access_token>
Content-Type: application/json
```

Request:

```json
{
    "message": "Where is my latest order?"
}
```

Illustrative response:

```json
{
    "message": "Your latest order is currently being processed."
}
```

## Example Customer Questions

- Show me all my orders.
- What is my latest order?
- What products did I purchase in my latest order?
- How much did I spend on my last order?
- Where is my shipment?
- Why is my order delayed?
- When will my order arrive?
- What is my tracking number?
- Has my order been delivered?

## Current MVP Limitations

- Read-only customer support enquiries
- No persistent conversation memory
- Each chat request is processed independently
- No token refresh or revocation mechanism
- Basic tool-level exception handling
- No streaming AI responses
- No RAG-based knowledge retrieval
- No production deployment or automated evaluation

This version focuses on demonstrating the foundational integration of Agentic AI with authenticated enterprise microservices.

## Future Roadmap

### Phase 1 – Advanced Agentic AI

- Conversation memory and checkpointing
- Customer-specific conversation isolation
- PostgreSQL-based persistent memory
- Advanced error handling
- Input and output guardrails
- Prompt injection protection
- Streaming responses
- RAG-based retail policy knowledge base
- Human-in-the-loop workflows

### Phase 2 – Observability and Evaluation

- LangSmith tracing
- Agent execution monitoring
- Tool selection evaluation
- Response correctness evaluation
- Token and cost monitoring
- Automated regression testing
- OpenTelemetry integration

### Phase 3 – Production Readiness

- Secure authentication lifecycle
- API resilience and rate limiting
- Docker and Docker Compose
- CI/CD using GitHub Actions
- Cloud deployment on AWS or Azure
- Production monitoring and alerting

## Project Objectives

This project demonstrates practical enterprise AI engineering concepts:

- Integration of Agentic AI with existing enterprise systems
- Secure AI-driven tool execution
- Microservices architecture
- Asynchronous and reactive backend development
- Customer-aware AI applications
- Separation of authentication, business logic and AI orchestration
- Progressive development toward production-ready AI systems

## Project Status

Version: MVP

Core end-to-end functionality has been implemented and tested locally. Advanced reliability, evaluation, observability and deployment capabilities are planned for subsequent versions.

## Author

Malathi Boggavarapu

Enterprise Software Engineering | Solution Architecture | Agentic AI | Cloud Computing

GitHub: [MalathiBoggavarapu](https://github.com/MalathiBoggavarapu)

This project is developed as a hands-on enterprise Agentic AI engineering initiative and technical portfolio project.
