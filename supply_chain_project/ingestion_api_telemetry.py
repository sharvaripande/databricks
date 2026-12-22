# # import requests

# # URL = "https://opensky-network.org/api/states/all"

# # def fetch_telemetry():

# #     response = requests.get(URL)

# #     print(response.status_code)

# data = {
#     "vehicle_id": "TRUCK205",
#     "location": "Hyderabad",
#     "speed": 72,
#     "temperature": 6.2,
#     "status": "DELAYED"
# }

# print(data["vehicle_id"])
# print(data["location"])
# print(data["temperature"])
# print(data["status"])

# print(data.get("temperature",0))
# print(data.get("id",0))

# print(data.get("height","Not available"))

# data = [
#     {"location": "Bengaluru", "speed": 65},
#     {"vehicle_id": "TRUCK102", "location": "Hyderabad", "speed": 72},
#     {"vehicle_id": "TRUCK103", "speed": 0}
# ]

# for vehicle in data:
#     print(f'Vehile is {vehicle.get("vehicle_id","None")}')

# data = [
#     {"vehicle_id": "TRUCK101", "speed": 65},
#     {"vehicle_id": "TRUCK102", "speed": None},
#     {"vehicle_id": "TRUCK103", "speed": -10},
#     {"vehicle_id": "TRUCK104", "speed": 0},
#     {"vehicle_id": "TRUCK105"}
# ]

# for vehicle in data:
#     vehicle_id = vehicle.get("vehicle_id",0)
#     if not vehicle.get("speed"): 
#         print("Missing speed")
#     elif vehicle.get("speed")<0:
#         print("Invalid speed")
#     elif vehicle.get("speed") is not None:
#         print("Valid record")
    
# data = [
#     {"vehicle_id": "TRUCK101", "speed": 65},
#     {"vehicle_id": "TRUCK102", "speed": None},
#     {"vehicle_id": "TRUCK103", "speed": -10},
#     {"vehicle_id": "TRUCK104", "speed": 0},
#     {"vehicle_id": "TRUCK105"}
# ]

# valid_records = []
# invalid_records = []

# for vehicle in data:
#     valid_records_condition = (vehicle.get("vehicle_id") is not None and
#                            vehicle.get("vehicle_id")!=0 and
#                             vehicle.get("speed") is not None and
#                             vehicle.get("speed") >= 0 
#                             )

#     if valid_records_condition:
#         valid_records.append(vehicle)
#     else:
#         invalid_records.append(vehicle)

# print(valid_records,'v')
# print(invalid_records,'i')

# ----------------------------------- practice -------------------------------------------------

# response={
#   "status": "success",
#   "batch_id": "BATCH_20261219_001",
#   "source": "vehicle_telemetry",
#   "total_records": 6,
#   "data": [
#     {
#       "vehicle_id": "V101",
#       "speed": 65,
#       "location": "Bengaluru",
#       "temperature": 32.5,
#       "status": "moving"
#     },
#     {
#       "vehicle_id": "V102",
#       "speed": null,
#       "location": "Mumbai",
#       "temperature": 31.2,
#       "status": "moving"
#     },
#     {
#       "vehicle_id": "V103",
#       "speed": -10,
#       "location": "Pune",
#       "temperature": 29.8,
#       "status": "moving"
#     },
#     {
#       "vehicle_id": "V104",
#       "speed": 0,
#       "location": "Delhi",
#       "temperature": 30.1,
#       "status": "stopped"
#     },
#     {
#       "vehicle_id": "V105",
#       "location": "Chennai",
#       "temperature": 33.0,
#       "status": "moving"
#     },
#     {
#       "vehicle_id": "V106",
#       "speed": 80,
#       "location": "Hyderabad",
#       "temperature": 28.5,
#       "status": "moving"
#     }
#   ]
# }


import requests
import logging
import time
import os
from dotenv import load_dotenv
from pathlib import Path
from oauth_client import get_access_token,invalidate_access_token

#This tells Python to locate .env in the same directory as your script, regardless of where you launch it.
BASE_DIR = Path(__file__).resolve().parent

load_dotenv(BASE_DIR/".env")
#Fail case
# load_dotenv(BASE_DIR/".env_backup")

#Check if .env is in current working directory
print(f"Current working directory", os.getcwd())
print(f"Environment file exists:", os.path.exists(".env"))

api_key = os.getenv("TELEMETRY_API_KEY")

if not api_key:
    raise ValueError("API key is missing")

print("API key loaded successfully")

logging.basicConfig(level=logging.INFO)

logger = logging.getLogger(__name__)


def fetch_telemetry(api_url, headers=None, max_retries=3,auth_mode="api_key"):

    if max_retries < 1:
        raise ValueError("max_retries must be at least 1")

    oauth_retry_used = False

    attempt = 0

    while attempt<max_retries:

        try:

            logger.info(
                "API request attempt %s",
                attempt + 1
            )

            # print("Outgoing header names:", list(headers.keys()) if headers else [])

            # response = requests.get(
            #     api_url,
            #     headers=headers,
            #     timeout=(2, 3)
            # )

            request = requests.Request(
                "GET",
                api_url,
                headers=headers
            )
            
            prepared_request = request.prepare()

            # print("Prepared request header names:",
            #     list(prepared_request.headers.keys()))

            response = requests.session().send(prepared_request,timeout=(2,3))

            response.raise_for_status()

            # Convert JSON response into Python dictionary
            payload = response.json()

            # Validate response structure
            if not isinstance(payload, dict):
                raise ValueError(
                    "API response must be a JSON object"
                )

            if payload.get("status") != "success":
                raise ValueError(
                    "API returned unsuccessful status"
                )

            records = payload.get("data")

            if not isinstance(records, list):
                raise ValueError(
                    "API data field must be a list"
                )

            logger.info("API ingestion successful")
            logger.info("Received %s records", len(records))

            return payload

        except requests.exceptions.Timeout:

            logger.warning("API request timed out")

        except requests.exceptions.ConnectionError:

            logger.warning("API connection failed")

        except requests.exceptions.HTTPError as e:

            status_code = e.response.status_code

            if status_code==401 and auth_mode=="oauth":

                if oauth_retry_used:
                    logger.error("OAuth authentication failed after token renewal")
                    raise

                logger.warning("OAuth token rejected. Requesting a fresh token")

                invalidate_access_token()

                new_token=get_access_token("http://localhost:8000/token")

                headers={
                    "Authorization": f"Bearer {new_token}"
                }

                oauth_retry_used=True

                continue

            # Retry server errors and rate limiting
            if status_code >= 500 or status_code == 429:

                logger.warning(
                    "Retryable HTTP error: %s",
                    status_code
                )

            else:
                # logger.exception(
                #     "Non-retryable HTTP error"
                # )
                logger.error(
                    "Non-retryable HTTP error" #For controlled production logging - You can retain logger.exception() for unexpected failures where the traceback is useful.
                )
                raise

        except (
            requests.exceptions.JSONDecodeError,
            ValueError
        ):

            logger.exception("Invalid API response")
            raise

        except requests.exceptions.RequestException:

            logger.exception("Unexpected API request failure")
            raise

        attempt+=1

        # Exponential backoff
        if attempt < max_retries:

            delay = 2 ** (attempt - 1)

            logger.info(
                "Retrying after %s seconds",
                delay
            )

            time.sleep(delay)

    # Execute only after all attempts fail
    raise RuntimeError(
        f"API ingestion failed after {max_retries} attempts"
    )

# API extraction
# API_URL = "http://localhost:8000/telemetry"
# payload = fetch_telemetry(API_URL)
