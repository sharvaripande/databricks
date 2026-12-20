import requests
import logging
import time

from keyvault_test import get_secret
from threading import Lock

# - _cached_token: stores the access token.
# - _token_expiry: stores its expiry time as a Unix timestamp.
# - _token_lock: prevents multiple threads from refreshing the token simultaneously.

_cached_token = None
_token_expiry = 0
_token_lock = Lock()

logger = logging.getLogger(__name__)

def get_access_token(token_url):

    # 1. Retrieve client ID and secret from Key Vault.
    # 2. Send a POST request to the authorization server.
    # 3. requests automatically constructs HTTP Basic Authentication.
    # 4. raise_for_status() detects HTTP failures such as 401.
    # 5. Parse the JSON response.
    # 6. Extract and return the access token.
    # One additional point: this is a teaching implementation. A production OAuth client should also validate the token response structure and expiry, and handle token caching and renewal.

    # - global allows the function to update the module-level cache variables later.
    # - _token_lock ensures only one thread performs the cache check and refresh at a time.
    # - time.time() returns the current Unix timestamp.
    # - _token_expiry - 300 means we stop reusing the token five minutes before expiry.

    # This is called double-checked token caching with synchronization in the broader concurrency pattern: threads wait for the lock, and once the first thread refreshes the token, subsequent threads find the updated cache.

    # One limitation: threading.Lock protects threads within one Python process. Multiple independent application processes or machines need a shared cache or another coordination mechanism.

    global _cached_token,_token_expiry

    with _token_lock:

        # Step 1: Check whether cached token is still valid
        if _cached_token and time.time() < _token_expiry - 300:
            logger.info("Reusing cached OAuth access token")
            return _cached_token

        logger.info("Cached token missing or nearing expiry. Requesting new token")

        #Step 2 - Get client credentials from azure key vault

        client_id = get_secret("telemetry-client-id")
        client_secret = get_secret("telemetry-client-secret")

        #Step 3 - Request a new access token

        try:
            response = requests.post(
                token_url,
                data={"grant_type":"client_credentials"},
                auth=(client_id,client_secret),
                timeout=10
            )

            response.raise_for_status()

            #Step 3 - Extract access token

            token_data = response.json()
            access_token = token_data.get("access_token")
            token_type = token_data.get("token_type")
            expires_in = token_data.get("expires_in")

            if not access_token:
                raise ValueError("Access token missing OAuth response")

            if not token_type=="Bearer":
                raise ValueError("Unsupported token type")

            if not isinstance(expires_in,int) or expires_in<=0:
                raise ValueError("Invalid token expiry")

            # Step 5: Store token and its expiry in cache
            _cached_token = access_token
            _token_expiry = time.time() + expires_in

            logger.info("OAuth access token retrieved and cached successfully")

            return _cached_token

        except requests.exceptions.RequestException:
            logger.exception("OAuth token request failed")
            raise

def invalidate_access_token():

    # - Clears the cached access token.
    # - Resets its expiry.
    # - Uses the same lock to prevent concurrent cache modification.

    global _cached_token,_token_expiry

    with _token_lock:
        _cached_token=None
        _token_expiry=0

        logger.info("Cached OAuth token invalidated")

if __name__ == "__main__":
    token_url = "http://localhost:8000/token"

    # token = get_access_token(token_url)
    # print("Access token retrieved", bool(token))
    
    print("\nFirst token request:")
    token1 = get_access_token(token_url)

    #Simulate token expiry
    _token_expiry = time.time() - 1 

    print("\nSecond token request:")
    token2 = get_access_token(token_url)

    print("\nThird token request:")
    token3 = get_access_token(token_url)

    print("\n========== TOKEN CACHE TEST ==========")

    print("Token 1 retrieved:", bool(token1))
    print("Token 2 retrieved:", bool(token2))
    print("Token 3 retrieved:", bool(token3))

    print("All tokens identical:", token1 == token2 == token3)

    