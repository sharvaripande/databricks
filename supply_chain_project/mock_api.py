from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import time

#---------client side--------------#
# import os
# from dotenv import load_dotenv

# load_dotenv()

# api_key = os.getenv("TELEMETRY_API_KEY")
# client_id = os.getenv("CLIENT_ID")
# client_secret = os.getenv("CLIENT_SECRET")

# if not all([api_key],[client_id],[client_secret]):
#     raise ValueError("Required credentials are missing")
#---------client side--------------#

class TelemetryAPIHandler(BaseHTTPRequestHandler):

    request_count=0

    def do_GET(self):

        #Test timeout
        # time.sleep(10)

        #           File "F:\Study\github\databricks\supply_chain_project\main.py", line 21, in run_pipeline
        #     payload = fetch_telemetry(api_url)
        #               ^^^^^^^^^^^^^^^^^^^^^^^^
        #   File "F:\Study\github\databricks\supply_chain_project\ingestion_api_telemetry.py", line 243, in fetch_telemetry
        #     raise RuntimeError(
        # RuntimeError: API ingestion failed after 3 attempts

        #Case 6 - Test whether retries actually work
        

        TelemetryAPIHandler.request_count += 1
        print(f"Request received: {TelemetryAPIHandler.request_count}")

        if self.path!= "/telemetry":
            self.send_response(404)
            self.end_headers()
            return

        #Validate API key
        expected_api_key = "practice-key-12345"
        provided_api_key = self.headers.get("x-api-key")

        print("API key header received:", provided_api_key is not None)
        print("API key matches:", provided_api_key == expected_api_key)

        if(provided_api_key!=expected_api_key):
            self.send_response(401)
            self.end_headers()
            return

        #Validate client authorization
        client_role = self.headers.get("x-client-role")

        if client_role != "telemetry-reader":
            self.send_response(403)
            self.end_headers()
            return

        #Case 1 - success
        payload = {
            "status": "success",
            "batch_id": "BATCH_001",
            "source": "vehicle_telemetry",
            "total_records": 6,

            "data": [
                {"vehicle_id": "V101", "speed": 65},
                {"vehicle_id": "V102", "speed": None},
                {"vehicle_id": "V103", "speed": -10},
                {"vehicle_id": "V104", "speed": 0},
                {"vehicle_id": "V105"},
                {"vehicle_id": "V106", "speed": 80}
            ]
        }

        # response_body = json.dumps(payload).encode("utf-8")

        # Case 2 - JSON malformed

        # response_body = b'''
        #     {
        #         "status": "success",
        #         "batch_id": "BATCH_002",
        #         "data": [
        #             {"vehicle_id": "V101", "speed": 65},
        #             {"vehicle_id": "V102", "speed": 70
        #         ]
            # '''
        #   ^^^^^^^^^^^^^^^
        # File "C:\Users\91830\AppData\Local\Packages\PythonSoftwareFoundation.Python.3.11_qbz5n2kfra8p0\LocalCache\local-packages\Python311\site-packages\requests\models.py", line 980, in json
        #     raise RequestsJSONDecodeError(e.msg, e.doc, e.pos)
        # requests.exceptions.JSONDecodeError: Expecting ',' delimiter: line 8 column 17 (char 247)

        #Case 3 – HTTP 200, valid JSON, but missing data field

        # payload = {
        #     "status": "success",
        #     "batch_id": "BATCH_003",
        #     "source": "vehicle_telemetry",
        #     "total_records": 0
        # }

        #         File "F:\Study\github\databricks\supply_chain_project\main.py", line 21, in run_pipeline
        #     payload = fetch_telemetry(api_url)
        #               ^^^^^^^^^^^^^^^^^^^^^^^^
        #   File "F:\Study\github\databricks\supply_chain_project\ingestion_api_telemetry.py", line 159, in fetch_telemetry
        #     raise ValueError("API data field must be a list")

        # response_body = json.dumps(payload).encode("utf-8")

        # Case 4 – API returns valid JSON with an empty data list.

        # payload = {
        #     "status": "success",
        #     "batch_id": "BATCH_004",
        #     "source": "vehicle_telemetry",
        #     "total_records": 0,
        #     "data": []
        # }

        # Case 5 – Unexpected data types and malformed records


        # payload = {
        #     "status": "success",
        #     "batch_id": "BATCH_005",
        #     "source": "vehicle_telemetry",
        #     "total_records": 6,

        #     "data": [
        #         {"vehicle_id": "V101", "speed": 65},
        #         {"vehicle_id": "V102", "speed": "fast"},
        #         {"vehicle_id": 103, "speed": 70},
        #         {"vehicle_id": "V104", "speed": 0},
        #         {"vehicle_id": "V105", "speed": 85.5},
        #         {"speed": 60}
        #     ]
        # }

        #         File "F:\Study\github\databricks\supply_chain_project\data_validation.py", line 118, in process
        #     errors = self.validator.validate(record)
        #              ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
        #   File "F:\Study\github\databricks\supply_chain_project\data_validation.py", line 67, in validate
        #     if not vehicle_id.strip():
        #            ^^^^^^^^^^^^^^^^
        # AttributeError: 'int' object has no attribute 'strip'
        
        response_body = json.dumps(payload).encode("utf-8")

        # if TelemetryAPIHandler.request_count<=5:
        #     self.send_response(500)
        #     self.end_headers()
        #     return
        
        #success
        self.send_response(200)

        #http 500 internal server error
        # self.send_response(500)
        #         Traceback (most recent call last):
        #   File "F:\Study\github\databricks\supply_chain_project\main.py", line 53, in <module>
        #     run_pipeline()
        #   File "F:\Study\github\databricks\supply_chain_project\main.py", line 21, in run_pipeline
        #     payload = fetch_telemetry(api_url)
        #               ^^^^^^^^^^^^^^^^^^^^^^^^
        #   File "F:\Study\github\databricks\supply_chain_project\ingestion_api_telemetry.py", line 144, in fetch_telemetry
        #     response.raise_for_status()
        #   File "C:\Users\91830\AppData\Local\Packages\PythonSoftwareFoundation.Python.3.11_qbz5n2kfra8p0\LocalCache\local-packages\Python311\site-packages\requests\models.py", line 1026, in raise_for_status
        #     raise HTTPError(http_error_msg, response=self)
        # requests.exceptions.HTTPError: 500 Server Error: Internal Server Error for url: http://localhost:8000/telemetry
     
        self.send_header("Content-Type","application/json")

        self.send_header("Content-length",str(len(response_body)))

        self.end_headers()

        self.wfile.write(response_body)

server=HTTPServer(("localhost",8000),TelemetryAPIHandler)

print("Mock API running at http://localhost:8000")

server.serve_forever()    

