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

response={
  "status": "success",
  "batch_id": "BATCH_20261219_001",
  "source": "vehicle_telemetry",
  "total_records": 6,
  "data": [
    {
      "vehicle_id": "V101",
      "speed": 65,
      "location": "Bengaluru",
      "temperature": 32.5,
      "status": "moving"
    },
    {
      "vehicle_id": "V102",
      "speed": null,
      "location": "Mumbai",
      "temperature": 31.2,
      "status": "moving"
    },
    {
      "vehicle_id": "V103",
      "speed": -10,
      "location": "Pune",
      "temperature": 29.8,
      "status": "moving"
    },
    {
      "vehicle_id": "V104",
      "speed": 0,
      "location": "Delhi",
      "temperature": 30.1,
      "status": "stopped"
    },
    {
      "vehicle_id": "V105",
      "location": "Chennai",
      "temperature": 33.0,
      "status": "moving"
    },
    {
      "vehicle_id": "V106",
      "speed": 80,
      "location": "Hyderabad",
      "temperature": 28.5,
      "status": "moving"
    }
  ]
}

import requests
import logging

logging.basicConfig(level=logging.INFO)

logger = logging.getLogger(__name__)

def fetch_telemetry(api_url,headers=None):
    try:
        response = requests.get(api_url,headers=headers,timeout=(5,30))

        response.raise_for_status()

        #Convert JSON response into Python dictionary
        payload = response.json()

        #Validate response structure
        if not isinstance(payload,dict):
            raise ValueError("API response must be a JSON object")

        if payload.get("status") != "success":
            raise ValueError("API returned unsuccessful status")

        records = payload.get("data")

        if not isinstance(records,list):
            raise ValueError("API data field must be a list")

        logger.info("Received %s telemetry records",len(records))

        return payload

    except requests.exceptions.Timeout:
        logger.exception("API request timed out")
        raise

    except requests.exceptions.RequestException:
        logger.exception("API request failed")
        raise

    except ValueError:
        logger.exception("Invalid API response")
        raise

#API extraction
API_URL = "https://api.supplychain.com/v1/telemetry"

payload = fetch_telemetry(API_URL)



