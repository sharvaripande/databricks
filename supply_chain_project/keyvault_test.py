from azure.identity import DefaultAzureCredential
from azure.keyvault.secrets import SecretClient

# def get_secret(secret_name):

#Your key vault URL
vault_url = "https://kv-supply-chain-learning.vault.azure.net/"

#Authenticate with Azure
credential = DefaultAzureCredential()

token = credential.get_token(
"https://vault.azure.net/.default"
    )

print("Azure authentication successful")

#Create key vault client
client = SecretClient(
        vault_url=vault_url,credential=credential)


def get_secret(secret_name:str) -> str:
    # - Authentication and the Key Vault client are created once, rather than every time a secret is requested.
    # - get_secret() can retrieve different secrets by name.
    # - The function returns the secret value without printing or logging it.
            
    #Retrieve the secret
    # secret = client.get_secret("telemetry-api-key")

    secret = client.get_secret(secret_name)

    print("Secret object retrieved:",secret is not None)
    print("Secret value exists:",secret.value is not None)

    if not secret.value:
        print(f"Secret {secret.value} is empty")
    
    # api_key=secret.value
    return secret.value

    #Never print the actual secret
    # if api_key:
    #     print("Secret retrieved successfully")

if __name__=="__main__":

        #Key based
        value = get_secret("telemetry-api-key")

        print("Key vault retrieval successful", value is not None)
        print("Secret is a string:", isinstance(value,str))
        print("Secret is not empty",bool(value))

        #Secret based OAuth2.0
        client_id = get_secret("telemetry-client-id")
        client_secret = get_secret("telemetry-client-secret")

        print("Client ID retrieved:", bool(client_id))
        print("Client secret retrieved:", bool(client_secret))
        print("Client ID is a string", isinstance(client_id,str))
        print("Client secret is a string", isinstance(client_secret,str))

