# Version - 1 with storage:entities:read:

# import os
# import requests

# # 1. Configuration
# ENV_ID = "vqh50026"  
# PLATFORM_TOKEN = os.getenv("DT_PLATFORM_TOKEN", "dt0s16.LA4SVO2J.UPYMUNSIDRP3BKDHV3DFN3RSN7PKXTHJQHOVBPH5UDK6Z4FOIPVVBPWR322X6CSD")

# # Note: Platform tokens use .apps.dynatrace.com
# BASE_URL = f"https://vqh50026.apps.dynatrace.com/platform/classic/environment-api/v2/entities"

# # 2. Platform tokens require 'Bearer' instead of 'Api-Token':
# headers = {
    # "Authorization": f"Bearer {PLATFORM_TOKEN}",
    # "Accept": "application/json; charset=utf-8",
# } 

# # 3. Query Parameters
# params = {
    # "entitySelector": 'type("HOST")', 
    # "pageSize": 50,
# }

# # 4. Execute Request
# response = requests.get(BASE_URL, headers=headers, params=params, timeout=15)

# if response.status_code == 200:
    # data = response.json()
    # print(f"Total matching entities: {data.get('totalCount', 0)}\n")
    # for entity in data.get("entities", []):
        # print(f"ID: {entity['entityId']} | Name: {entity['displayName']}")
# else:
    # print(f"Error {response.status_code}: {response.text}")

# Output:
    
# $ python dynatrace_API_with_token.py
# Error 403: {"error":{"code":403,"message":"OAuth token is missing required scope. Use one of: [environment-api:entities:read]"}}

# Version - 2 with storage:entities:read, storage:buckets:read:

# import os
# import requests

# ENV_ID = "vqh50026"
# PLATFORM_TOKEN = os.getenv("DT_PLATFORM_TOKEN", "dt0s16.LA4SVO2J.UPYMUNSIDRP3BKDHV3DFN3RSN7PKXTHJQHOVBPH5UDK6Z4FOIPVVBPWR322X6CSD")

# URL = f"https://vqh50026.apps.dynatrace.com/platform/storage/query/v1/query:execute"

# headers = {
    # "Authorization": f"Bearer {PLATFORM_TOKEN}",
    # "Content-Type": "application/json",
    # "Accept": "application/json",
# }

# # Fetch hosts, services, or processes using DQL
# # Common entity tables: dt.entity.host, dt.entity.service, dt.entity.process_group
# payload = {
    # "query": "fetch dt.entity.host | fields id, entity.name | limit 50",
    # "requestTimeoutMilliseconds": 10000,
# }

# response = requests.post(URL, headers=headers, json=payload, timeout=15)

# if response.status_code == 200:
    # data = response.json()
    # # Immediate results sit under result.records (or state == RUNNING for large queries)
    # records = data.get("result", {}).get("records", [])
    # print(f"Found {len(records)} entities:\n")
    # for record in records:
        # print(f"ID: {record.get('id')} | Name: {record.get('entity.name')}")
# else:
    # print(f"Error {response.status_code}: {response.text}")
    
# Output: 

# $ python dynatrace_API_with_token.py
# Error 400: {"error":{"message":"UNKNOWN_DATA_OBJECT","details":{"exceptionType":"DQL-SYNTAX-ERROR","errorType":"UNKNOWN_DATA_OBJECT","errorMessage":"dt.entity.host isn't a valid data object.","arguments":["dt.entity.host"],"queryString":"fetch dt.entity.host | fields id, entity.name | limit 50","errorMessageFormatSpecifierTypes":["INPUT_QUERY_PART"],"errorMessageFormat":"%1$s isn't a valid data object.","queryId":"01a21be8-f05e-7410-83dd-c0d111830239","syntaxErrorPosition":{"start":{"column":7,"index":6,"line":1},"end":{"column":20,"index":19,"line":1}}},"code":400}}

# $ python dynatrace_API_with_token.py
# Error 403: {"error":{"code":403,"message":"OAuth token is missing required scope. Use one of: [environment-api:entities:read]"}}

# Version - 3 with storage:entities:read, storage:buckets:read, storage:smartscape:read:

import os
import time
import requests

ENV_ID = "vqh50026"
PLATFORM_TOKEN = os.getenv("DT_PLATFORM_TOKEN", "dt0s16.BKFRAHHS.7X2OUPJ5HQ2G77EXCWF5WNX6JN4JOK2HWCH6CQ7MZBFI3JB3WWQDDI4DDBO4S4AE")

BASE_URL = f"https://vqh50026.apps.dynatrace.com/platform/storage/query/v1"
EXECUTE_URL = f"{BASE_URL}/query:execute"
POLL_URL = f"{BASE_URL}/query:poll"

headers = {
    "Authorization": f"Bearer {PLATFORM_TOKEN}",
    "Content-Type": "application/json",
    "Accept": "application/json",
}

# Query all Smartscape entities (or filter with smartscapeNodes "HOST" / "SERVICE")
payload = {
    # "query": 'smartscapeNodes "*" | fields id, type, name | limit 50',
    # "query": 'smartscapeNodes HOST | fields id, name',
    # "query": """
    # smartscapeNodes PROCESS
    # | traverse runs_on, HOST, fieldsKeep: name
    # | fields process_name = dt.traverse.history[0][name], host_name = name
    # | limit 20
    # """,
    "query": 'smartscapeEdges "*" | summarize count(), by:{source_type, type, target_type}',
    "requestTimeoutMilliseconds": 10000,
}

response = requests.post(EXECUTE_URL, headers=headers, json=payload, timeout=15)

if response.status_code in (200, 202):
    data = response.json()

    # Poll if Grail is still executing the query
    while data.get("state") == "RUNNING" and "requestToken" in data:
        time.sleep(1)
        poll_resp = requests.get(
            POLL_URL,
            headers=headers,
            params={"request-token": data["requestToken"]},
            timeout=15,
        )
        poll_resp.raise_for_status()
        data = poll_resp.json()

    records = data.get("result", {}).get("records", [])
    print(f"Found {len(records)} entities:\n")
    for record in records:
        print(f"Type: {record.get('type')} | ID: {record.get('id')} | Name: {record.get('name')}")
else:
    print(f"Error {response.status_code}: {response.text}")