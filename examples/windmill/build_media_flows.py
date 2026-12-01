import argparse
import json
from pathlib import Path


PRODUCTS = {"suno": "Suno", "veo": "Veo", "seedance": "Seedance"}
ROOT = Path(__file__).resolve().parent


def inline_script(step: str, path: Path, inputs: dict[str, str]) -> dict:
    return {
        "id": step,
        "value": {
            "type": "rawscript",
            "language": "python3",
            "content": path.read_text(),
            "input_transforms": {name: {"type": "javascript", "expr": expr} for name, expr in inputs.items()},
        },
    }


def build_flow(slug: str, label: str) -> dict:
    scripts = ROOT / slug
    connection = "flow_input.connection"
    return {
        "summary": f"Submit and check a {label} task",
        "description": f"Submit one confirmed {label} request and check its original task ID once.",
        "value": {
            "modules": [
                inline_script("submit", scripts / "submit.py", {
                    "connection": connection,
                    "prompt": "flow_input.prompt",
                    "model": "flow_input.model",
                    "confirm_generation": "flow_input.confirm_generation",
                }),
                inline_script("lookup", scripts / "get_task.py", {
                    "connection": connection,
                    "task_id": "results.submit.task_id",
                }),
            ],
        },
        "schema": {
            "type": "object",
            "properties": {
                "connection": {"type": "object", "format": "resource-ace_data_cloud"},
                "prompt": {"type": "string"},
                "model": {"type": "string"},
                "confirm_generation": {"type": "boolean", "default": False},
            },
            "required": ["connection", "prompt", "model", "confirm_generation"],
        },
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Export one independent Windmill OpenFlow per media product.")
    parser.add_argument("output", type=Path)
    output = parser.parse_args().output
    output.mkdir(parents=True, exist_ok=True)
    for slug, label in PRODUCTS.items():
        (output / f"{slug}.flow.json").write_text(json.dumps(build_flow(slug, label), indent=2) + "\n")


if __name__ == "__main__":
    main()
