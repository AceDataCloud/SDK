#requirements:
#acedatacloud==2026.11.29.0

from typing import TypedDict

from acedatacloud import AceDataCloud


class ace_data_cloud(TypedDict):
    token: str


def main(connection: ace_data_cloud, task_id: str) -> dict:
    """Retrieve one existing Seedance task from the same application."""
    token, task_id = connection.get("token", "").strip(), task_id.strip()
    if not token or not task_id:
        raise ValueError("Select a resource and enter the original task ID.")

    with AceDataCloud(api_token=token, base_url="https://api.acedata.cloud", max_retries=0) as client:
        record = client.tasks.get(task_id, service="seedance")
    if not record or record.get("id") != task_id:
        raise LookupError("No matching task was returned for this service and application.")
    response = record.get("response")
    if isinstance(response, dict) and response.get("task_id") not in (None, task_id):
        raise LookupError("The result does not match the original task ID.")
    return {"service": "Seedance", "task_id": task_id, "finished_at": record.get("finished_at"), "response": response}
