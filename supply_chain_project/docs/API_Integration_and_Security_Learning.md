# API Integration and Security – Hands-on Implementation

## 1. Project Overview

This document records the hands-on implementation of a Python-based REST API integration and security learning project using a Supply Chain Vehicle Telemetry scenario.

The objective was to understand how a data engineering application securely consumes an external REST API, handles authentication, retrieves secrets, validates incoming data, manages failures, and orchestrates ingestion.

The implementation covers two authentication approaches:

1. API Key Authentication
2. OAuth 2.0 Client Credentials Flow

It also demonstrates Azure Key Vault integration, access-token caching, HTTP error handling, retry mechanisms, and data-quality validation.

**Project type:** Hands-on learning / simulation  
**Programming language:** Python  
**Cloud services:** Azure Key Vault  
**API:** Local mock REST API  
**Scenario:** Supply Chain Vehicle Telemetry Ingestion

---

## 2. Technology Stack

| Technology | Purpose |
|---|---|
| Python | API client and pipeline implementation |
| Requests | HTTP communication |
| REST API | Telemetry data consumption |
| JSON | API request/response data format |
| python-dotenv | Local environment variable management |
| Azure Key Vault | Secure credential storage |
| Azure Identity | Azure authentication |
| DefaultAzureCredential | Local Azure CLI authentication and supported Azure identity mechanisms |
| HTTPServer | Local mock API implementation |
| Logging | Pipeline execution and error logging |
| Git / GitHub | Source control and documentation |

### Python packages

```bash
pip install requests
pip install python-dotenv
pip install azure-identity
pip install azure-keyvault-secrets
```

---

## 3. Project Structure

```text
supply_chain_project/
│
├── ingestion_api_telemetry.py
├── oauth_client.py
├── keyvault_test.py
├── data_validation.py
├── main.py
├── mock_api.py
├── .env
├── .gitignore
│
└── docs/
    └── API_Integration_and_Security_Learning.md
```

### Component responsibilities

| File | Responsibility |
|---|---|
| `main.py` | Main pipeline orchestration and authentication-mode selection |
| `ingestion_api_telemetry.py` | API requests, HTTP response handling, JSON validation, retries and OAuth 401 recovery |
| `oauth_client.py` | OAuth token acquisition, validation, caching and invalidation |
| `keyvault_test.py` | Azure Key Vault secret retrieval |
| `data_validation.py` | Incoming record validation and data-quality reporting |
| `mock_api.py` | Local mock API with API-key and OAuth authentication |

---

## 4. End-to-End Architecture

```text
                   Python Pipeline
                         |
                         v
                     main.py
                         |
             Authentication Mode Selection
                  /              \
                 /                \
           API Key                 OAuth 2.0
              |                       |
              v                       v
         Azure Key Vault         oauth_client.py
              |                       |
              v                       v
        Retrieve API Key       Retrieve Client ID
                               and Client Secret
                                      |
                                      v
                               Azure Key Vault
                                      |
                                      v
                              OAuth Token Endpoint
                                      |
                                      v
                               Access Token
                                      |
                                      v
                              Token Cache
                  \                    /
                   \                  /
                    v                v
                  ingestion_api_telemetry.py
                              |
                              v
                       REST API Request
                              |
                              v
                         mock_api.py
                              |
                              v
                         JSON Response
                              |
                              v
                     Response Validation
                              |
                              v
                      data_validation.py
                              |
                              v
                     Valid / Rejected Records
                              |
                              v
                       Quality Report
```

---

## 5. REST API Fundamentals

The project uses a simulated REST API endpoint:

```text
http://localhost:8000/telemetry
```

The mock API returns vehicle telemetry records in JSON format.

Example response:

```json
{
  "status": "success",
  "batch_id": "BATCH_001",
  "source": "vehicle_telemetry",
  "total_records": 6,
  "data": [
    {"vehicle_id": "V101", "speed": 65},
    {"vehicle_id": "V102", "speed": null},
    {"vehicle_id": "V103", "speed": -10},
    {"vehicle_id": "V104", "speed": 0},
    {"vehicle_id": "V105"},
    {"vehicle_id": "V106", "speed": 80}
  ]
}
```

The client performs the following operations:

1. Constructs an HTTP GET request.
2. Adds the appropriate authentication headers.
3. Sends the request to the API.
4. Checks the HTTP response status.
5. Parses the JSON response.
6. Validates the response structure.
7. Extracts the telemetry records.
8. Passes the records to the data-quality framework.

---

## 6. API Key Authentication

### 6.1 Concept

API Key authentication uses a predefined credential to identify an application or integration.

The client sends the API key in an HTTP request header.

Example:

```python
headers = {
    "x-api-key": api_key,
    "x-client-role": "telemetry-reader"
}
```

The mock API validates the API key.

```python
expected_api_key = "practice-key-12345"

provided_api_key = self.headers.get("x-api-key")

if provided_api_key == expected_api_key:
    authenticated = True
```

The mock implementation also checks a client-role header.

**Important:** The caller-supplied `x-client-role` header is only a teaching simulation. A real API must not trust a role asserted by an untrusted caller. Authorization should be based on trusted identity claims and server-side permissions.

### 6.2 Why use HTTP headers instead of URL parameters?

Avoid:

```text
http://localhost:8000/telemetry?api_key=my-secret-key
```

Prefer:

```python
headers = {
    "x-api-key": api_key
}
```

Credentials in URLs can be captured in application logs, access logs, monitoring systems and other diagnostic records.

HTTPS protects credentials in transit, but does not prevent applications from accidentally logging them.

### 6.3 API Key testing

Tested scenarios:

| Scenario | Expected result | Observed result |
|---|---|---|
| Valid API key | HTTP 200 | Successful |
| Invalid API key | HTTP 401 | Successful test |
| Missing API key | HTTP 401 | Tested through authentication logic |
| Invalid client role | HTTP 403 | Successful test |

---

## 7. Environment Variables and Secret Management

### 7.1 Local environment configuration

A `.env` file was created for local development.

Example:

```text
TELEMETRY_API_KEY=my-secret-api-key
CLIENT_ID=my-client-id
CLIENT_SECRET=my-client-secret
```

The application uses `python-dotenv` to load environment variables.

```python
from dotenv import load_dotenv
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

load_dotenv(BASE_DIR / ".env")
```

Using `Path(__file__).resolve().parent` helps locate the environment file relative to the Python module rather than relying on the terminal's current working directory.

### 7.2 Git security

The `.gitignore` file includes:

```gitignore
.env
.env.*
!.env.example

__pycache__/
*.py[cod]

venv/
.venv/

.vscode/
```

Never commit actual credentials, access tokens, API keys or client secrets.

**Important:** `.gitignore` does not remove a file that Git already tracks. Check whether `.env` is tracked:

```bash
git ls-files .env
```

If it is tracked, remove it from Git's index:

```bash
git rm --cached .env
```

If a real credential was exposed in Git history or pushed to a remote repository, rotate or revoke it. Removing it from the latest commit is not sufficient.

---

## 8. Azure Key Vault Integration

### 8.1 Objective

Azure Key Vault is used to store credentials securely rather than embedding them in application code.

A practice Azure Key Vault was created with the following configuration:

| Property | Configuration |
|---|---|
| Resource Group | `rg-supply-chain-learning` |
| Key Vault | `kv-supply-chain-learning` |
| Pricing Tier | Standard |
| Permission Model | Azure RBAC |

Practice secrets created:

- `telemetry-api-key`
- `telemetry-client-id`
- `telemetry-client-secret`

The values used in this learning environment are dummy credentials.

### 8.2 Authentication

The application uses:

```python
from azure.identity import DefaultAzureCredential
```

and:

```python
credential = DefaultAzureCredential()
```

During local development, Azure CLI authentication was configured using:

```bash
az login
```

The authenticated identity was granted the `Key Vault Secrets User` role for reading secrets.

### 8.3 Secret retrieval

```python
from azure.identity import DefaultAzureCredential
from azure.keyvault.secrets import SecretClient

VAULT_URL = "https://kv-supply-chain-learning.vault.azure.net/"

credential = DefaultAzureCredential()

client = SecretClient(
    vault_url=VAULT_URL,
    credential=credential
)

def get_secret(secret_name: str) -> str:

    secret = client.get_secret(secret_name)

    if not secret.value:
        raise ValueError(
            f"Secret '{secret_name}' is empty"
        )

    return secret.value
```

Usage:

```python
api_key = get_secret("telemetry-api-key")

client_id = get_secret("telemetry-client-id")

client_secret = get_secret("telemetry-client-secret")
```

### 8.4 Production considerations

For supported Azure-hosted applications, Managed Identity can eliminate the need to store Azure credentials in application configuration.

The identity must be enabled and granted the appropriate Key Vault permissions.

For Azure Databricks, the Key Vault integration and identity configuration must follow the workspace's supported authentication and secret-management approach.

---

## 9. OAuth 2.0 – Client Credentials Flow

### 9.1 Concept

OAuth 2.0 Client Credentials is commonly used for machine-to-machine authentication.

It allows an application to obtain an access token using its own client credentials, without an interactive user login.

The flow:

1. Client retrieves its client ID and client secret.
2. Client sends the credentials to the token endpoint.
3. Token endpoint validates the client.
4. Token endpoint issues an access token.
5. Client sends the token to the resource API.
6. Resource API validates the token and its permissions.

### 9.2 Token request

The implementation uses:

```python
response = requests.post(
    token_url,
    data={
        "grant_type": "client_credentials"
    },
    auth=(client_id, client_secret),
    timeout=10
)
```

This uses HTTP Basic authentication for the client credentials in the local simulation. Real OAuth providers may support or require different client-authentication methods.

### 9.3 Token response

The mock token endpoint returns:

```json
{
  "access_token": "practice-access-token-1",
  "token_type": "Bearer",
  "expires_in": 3600,
  "scope": "telemetry.read"
}
```

### 9.4 Bearer-token request

The client sends the access token in the Authorization header:

```python
headers = {
    "Authorization": f"Bearer {access_token}"
}
```

The client secret is not sent to the telemetry resource API.

---

## 10. OAuth Token Validation and Caching

### 10.1 Why cache access tokens?

Requesting a new access token for every API request creates unnecessary authentication traffic.

Token caching helps:

- Reduce token endpoint calls.
- Improve API request efficiency.
- Avoid unnecessary authentication overhead.
- Reuse a valid token until it approaches expiry.

### 10.2 Token cache implementation

The OAuth client maintains:

```python
_cached_token = None
_token_expiry = 0
```

A lock is used to coordinate token acquisition between threads within the same Python process:

```python
from threading import Lock

_token_lock = Lock()
```

The cache is checked before requesting a new token:

```python
if _cached_token and time.time() < _token_expiry - 300:
    logger.info("Reusing cached OAuth access token")
    return _cached_token
```

The five-minute early-refresh window helps avoid using a token too close to expiry.

### 10.3 Token response validation

The implementation checks:

- Access token exists.
- Token type is Bearer.
- Expiry is a positive numeric value.

The expiry check also rejects Boolean values, even though Python treats `bool` as a subclass of `int`.

### 10.4 Cache expiry

After successful token retrieval:

```python
_cached_token = access_token

_token_expiry = time.time() + expires_in
```

The token is reused while it remains within the cache's validity window.

**Production consideration:** A process-local lock does not coordinate token refresh across multiple application instances. Distributed deployments may need a shared cache or another coordination mechanism.

---

## 11. HTTP 401 Handling and Automatic Token Renewal

### 11.1 Problem

An access token may be rejected because it has expired, been revoked, or become invalid.

Repeating the same API request with the same invalid token will not solve the problem.

### 11.2 Implemented recovery process

The API ingestion module includes:

```python
invalidate_access_token()
```

When an OAuth-authenticated telemetry request receives HTTP 401:

1. Check that the authentication mode is OAuth.
2. Check whether token renewal has already been attempted.
3. Invalidate the cached token.
4. Request a fresh token.
5. Replace the Authorization header.
6. Retry the original telemetry request once.
7. If the renewed token is also rejected, raise the exception.

### 11.3 Token invalidation

```python
def invalidate_access_token():

    global _cached_token, _token_expiry

    with _token_lock:

        _cached_token = None
        _token_expiry = 0

        logger.info("Cached OAuth token invalidated")
```

### 11.4 Why only one renewal attempt?

An unlimited authentication retry loop can create unnecessary load and hide configuration problems.

The implementation allows one token renewal attempt per API call. If the renewed token is rejected, the error is propagated.

### 11.5 Authentication versus normal retry logic

These are separate scenarios:

| Failure | Handling |
|---|---|
| OAuth HTTP 401 | Invalidate token and renew once |
| API-key HTTP 401 | Fail without repeating the same credential |
| HTTP 403 | Fail; authorization is insufficient |
| HTTP 429 | Retry according to retry policy |
| HTTP 5xx | Retry according to retry policy |
| Timeout | Retry according to retry policy |
| Connection error | Retry according to retry policy |
| Invalid JSON | Fail; do not retry as a transient HTTP error |

The retry implementation uses exponential backoff:

```python
delay = 2 ** (attempt - 1)

time.sleep(delay)
```

For three normal retry attempts, the delays are one second and two seconds between attempts.

The OAuth renewal path is kept separate from the normal retry counter so that a 401 renewal does not consume a normal transient-failure retry.

---

## 12. Testing the OAuth Renewal Scenario

A successful token-renewal test was implemented using the local mock API.

### 12.1 Mock token generation

The mock API maintains:

```python
token_count = 0
current_access_token = None
first_token_rejected = False
```

Each token request generates a different token:

```python
TelemetryAPIHandler.token_count += 1

new_token = (
    f"practice-access-token-"
    f"{TelemetryAPIHandler.token_count}"
)

TelemetryAPIHandler.current_access_token = new_token
```

The token response returns the generated value:

```python
response = {
    "access_token": new_token,
    "token_type": "Bearer",
    "expires_in": 3600,
    "scope": "telemetry.read"
}
