#requirements:
#acedatacloud==2026.11.29.0

from typing import TypedDict

from acedatacloud import AceDataCloud


class ace_data_cloud(TypedDict):
    token: str


def main(connection: ace_data_cloud, prompt: str, model: str, confirm_generation: bool = False) -> dict:
    """Submit one Seedance generation and return its task ID."""
    token = connection.get("token", "").strip()
    prompt, model = prompt.strip(), model.strip()
    if confirm_generation is not True:
        raise ValueError("Confirm the generation and its price before submitting.")
    if not token or not prompt or not model:
        raise ValueError("Select a resource and enter a prompt and a public model ID.")

    with AceDataCloud(api_token=token, base_url="https://api.acedata.cloud", max_retries=0) as client:
        result = client.seedance.generate(
            model=model, content=[{"type": "text", "text": prompt}], async_=True
        )
        task_id = result.id
    if not isinstance(task_id, str) or not task_id.strip():
        raise LookupError("No task ID was returned. Check the original application history before retrying.")
    return {"service": "Seedance", "task_id": task_id}
