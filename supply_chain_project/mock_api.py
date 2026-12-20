from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import time
import base64
from urllib.parse import parse_qs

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

    token_count=0
    current_access_token=None
    first_token_rejected=False

    #OAuth 2.0
    #     - do_POST() handles HTTP POST requests.
    # - /token represents the OAuth token endpoint.
    # - The response simulates an access token valid for 3600 seconds.
    # - Bearer indicates how the client will present the token.

    def do_POST(self):
        if self.path == "/token":
            
            #Read client credentials
            # client_id = self.headers.get("x-client-id")
            # client_secret = self.headers.get("x-client-secret")

            auth_header = self.headers.get("Authorization")

            content_length = int(self.headers.get("Content-length",0))
            body = self.rfile.read(content_length).decode("utf-8")

            form_data = parse_qs(body)

            grant_type = form_data.get("grant_type",[None])[0]

            if grant_type!="client_credentials":
                self.send_response(400)
                self.end_headers()
                return

            client_id=None
            client_secret=None

            if auth_header and auth_header.startswith("Basic "):
                encoded_credentials = auth_header.split(" ",1)[1]

                #Important: Base64 is encoding, not encryption. Always use HTTPS with Basic Authentication in real systems.
                decoded_credentials = base64.b64decode(encoded_credentials).decode("utf-8")

                client_id,client_secret=decoded_credentials.split(":",1)

            #Validate client credentials
            if client_id!="my-client-id" or client_secret!="my-client-secret":
                self.send_response(401)
                self.end_headers()
                return

            #Issue a new access token
            TelemetryAPIHandler.token_count+=1

            new_token=f"practice-access-token-{TelemetryAPIHandler.token_count}"

            TelemetryAPIHandler.current_access_token=new_token
            
            #Issue access token
            self.send_response(200)
            self.send_header("Content-Type","application/json")
            self.end_headers()

            response = {
                "access_token":new_token,
                "token_type": "Bearer",
                "expires_in": 3600,
                "scope": "telemetry.read"
            }

            print(f"OAuth token issued: Token {TelemetryAPIHandler.token_count}")

            self.wfile.write(json.dumps(response).encode("utf-8"))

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

        # ----------------------------------------
        # AUTHENTICATION: API KEY OR OAUTH TOKEN
        # ----------------------------------------

        #Validate API key
        expected_api_key = "practice-key-12345"
        expected_token = TelemetryAPIHandler.current_access_token

        provided_api_key = self.headers.get("x-api-key")
        auth_header = self.headers.get("Authorization")

        authenticated = False

        #Option 1 - API Key authentication

        if provided_api_key is not None:

            # print("API key header received:", provided_api_key is not None)
            # print("API key matches:", provided_api_key == expected_api_key)

            # if(provided_api_key!=expected_api_key):
            #     self.send_response(401)
            #     self.end_headers()
            #     return

            if provided_api_key==expected_api_key:
                authenticated=True

                print("Authentication method: API key")

                #Validate client authorization
                client_role = self.headers.get("x-client-role")

                if client_role != "telemetry-reader":
                    self.send_response(403)
                    self.end_headers()
                    return

        # Option 2: OAuth Bearer token authentication
        elif auth_header is not None and auth_header.startswith("Bearer "):

            provided_token = auth_header.split(" ",1)[1]

            if provided_token==expected_token:

                    # - First token is valid according to the mock server, but we deliberately reject it once.
                    # - Your client receives HTTP 401.
                    # - Your OAuth handler invalidates the cached token and requests another.
                    # - The second token should be accepted.

                if (
                    TelemetryAPIHandler.token_count==1
                    and not TelemetryAPIHandler.first_token_rejected
                ):
                    TelemetryAPIHandler.first_token_rejected= True

                    print("Simulating HTTP 401: First OAuth token rejected")

                    self.send_response(401)
                    self.end_headers()
                    return

                authenticated=True

                print("Authentication method: OAuth")

        if not authenticated:
            self.send_response(401)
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

