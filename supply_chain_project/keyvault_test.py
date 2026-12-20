from azure.identity import DefaultAzureCredential
from azure.keyvault.secrets import SecretClient

def get_secret(secret_name):

    #Your key vault URL
    vault_url = "https://kv-supply-chain-learning.vault.azure.net/"

    #Authenticate with Azure
    credential = DefaultAzureCredential()

    #Create key vault client
    client = SecretClient(
            vault_url=vault_url,credential=credential)

    #Retrieve the secret
    # secret = client.get_secret("telemetry-api-key")

    secret = client.get_secret(secret_name)

    # api_key=secret.value
    return secret.value

    #Never print the actual secret
    # if api_key:
    #     print("Secret retrieved successfully")
