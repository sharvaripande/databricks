import logging

from ingestion_api_telemetry import fetch_telemetry
from data_validation import DataQualityProcessor,generate_report
from keyvault_test import get_secret
from oauth_client import get_access_token

AUTH_MODE = "oauth"

logging.basicConfig(
    level = logging.INFO,
    format = "%(asctime)s | %(levelname)s | %(message)s"
)

logger = logging.getLogger("azure").setLevel(logging.WARNING)

logger = logging.getLogger(__name__)
 
def run_pipeline():
    api_url = "http://localhost:8000/telemetry"

    try:

        #Step 1 Fetch API response
        logger.info("Starting telemetry ingestion")

        if AUTH_MODE=="api_key":

            api_key = get_secret("telemetry-api-key")

            if not isinstance(api_key,str) or not api_key:
                raise ValueError("Telemetry API key was not retrieved")

            headers= {"x-api-key": api_key,    
                    "x-client-role": "telemetry-reader"}

        elif AUTH_MODE=="oauth":
            token_url = "http://localhost:8000/token"

            access_token = get_access_token(token_url)

            headers={
                "Authorization": f"Bearer {access_token}"
            }

        else:
            raise ValueError(f"Unsupported authentication mode {AUTH_MODE}")

        #Case failure invalid api key
        # headers= {"x-api-key": "wrong-practice-key"}

        # print("Header dictionary exists:", bool(headers))
        # print("API key header exists:","x-api-key" in headers)

        payload = fetch_telemetry(api_url,headers=headers,auth_mode=AUTH_MODE)

        # Step 2 Extract metadata
        batch_id = payload.get("batch_id")
        source = payload.get("source")

        logger.info("Batch ID: %s",batch_id)
        logger.info("Source: %s",source)

        #Step 3 Extract records from JSON
        records = payload["data"]

        logger.info("Extracted %s records",len(records))

        #Step 4 Run data quality framework
        processor = DataQualityProcessor()

        result = processor.process(records)

        #Step 5 Generate quality report
        generate_report(result)

        logger.info("Pipeline execution completed")

        return result

    except Exception:

        logger.exception("Pipeline execution failed")
        raise

if __name__ == "__main__":
    run_pipeline()