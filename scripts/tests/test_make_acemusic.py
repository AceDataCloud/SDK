import json
import subprocess
import unittest
from pathlib import Path

from make_iml_fixture import evaluate_request_body
from test_make_suno_contract import EVALUATOR

APP = Path(__file__).resolve().parents[2] / "examples/make/acemusic"


def read(name):
    return json.loads((APP / name).read_text())


class AceMusicMakeTests(unittest.TestCase):
    def test_manifest_loads_all_local_files_and_fixed_routes(self):
        manifest = read("makecomapp.json")
        self.assertEqual(manifest["origins"], [])
        modules = manifest["components"]["module"]
        self.assertEqual(len(modules), 14)
        universal = modules["makeAnApiCall"]
        self.assertEqual(universal["moduleType"], "universal")
        for module_id, module in modules.items():
            files = module["codeFiles"]
            communication = read(files["communication"])
            if module_id == "makeAnApiCall":
                self.assertEqual(
                    communication["url"], "https://api.acedata.cloud{{parameters.url}}"
                )
            else:
                self.assertIn(
                    communication["url"],
                    [
                        "/acemusic/audios",
                        "/acemusic/tasks",
                        "/acemusic/lyrics",
                        "/acemusic/assets",
                    ],
                )
            self.assertEqual(module["connection"], "apiKey")
            self.assertEqual(
                set(communication["response"]["output"]),
                {field["name"] for field in read(files["interface"])},
            )
            self.assertIsInstance(read(files["mappableParams"]), list)
        custom = read("custom-communication.json")["body"]
        self.assertTrue(custom["custom"])
        self.assertEqual(custom["lyric"], "{{parameters.lyric}}")

    def test_mashup_preserves_two_tracks_and_accepts_a_third(self):
        request = read("mashup-communication.json")
        parameters = {"first_audio_id": "first", "second_audio_id": "second"}
        two = evaluate_request_body(request, parameters)
        self.assertEqual(two["mashup_audio_ids"], ["first", "second"])
        self.assertNotIn("style_influence", two)
        three = evaluate_request_body(
            request, {**parameters, "third_audio_id": "third", "style_influence": 47}
        )
        self.assertEqual(three["mashup_audio_ids"], ["first", "second", "third"])
        self.assertEqual(three["style_influence"], 47)

    def test_style_influence_is_optional_and_only_sent_for_v11(self):
        cover = read("cover-communication.json")
        custom = read("custom-communication.json")
        self.assertNotIn("style_influence", evaluate_request_body(cover, {}))
        self.assertEqual(
            evaluate_request_body(cover, {"style_influence": 47})["style_influence"], 47
        )
        for model in ("acemusic-v1.1", "acemusic-v1"):
            with self.subTest(model=model):
                parameters = {"model": model, "style_influence": 47}
                body = evaluate_request_body(custom, parameters)
                self.assertEqual(
                    body.get("style_influence"), 47 if model.endswith(".1") else None
                )

    def test_asset_import_result_has_no_audio_entries(self):
        response = {
            "id": "job",
            "state": "succeeded",
            "response": {
                "task_id": "job",
                "status": "succeeded",
                "data": {"type": "midi", "id": "asset", "status": "available"},
            },
        }
        run = subprocess.run(
            ["node", "-e", EVALUATOR],
            input=json.dumps(
                {
                    "taskId": "job",
                    "body": response,
                    "communication": read("retrieve-communication.json"),
                }
            ),
            text=True,
            capture_output=True,
            check=True,
        )
        output = json.loads(run.stdout)
        self.assertEqual((output["asset_type"], output["asset_id"]), ("midi", "asset"))
        self.assertEqual(output["audio_urls"], [])
        self.assertEqual(output["lyrics"], [])

    def test_task_state_and_delivered_audio(self):
        for status, urls in [
            ("partial_failed", ["https://example.com/done.mp3"]),
            ("processing", []),
            ("failed", []),
            ("submission_unknown", []),
        ]:
            response = {
                "id": "saved",
                "state": status,
                "response": {
                    "status": status,
                    "task_id": "saved",
                    "data": [
                        {
                            "state": "succeeded",
                            "audio_url": "https://example.com/done.mp3",
                        },
                        {
                            "state": "failed",
                            "audio_url": "https://example.com/rejected.mp3",
                        },
                    ],
                },
            }
            if status == "submission_unknown":
                response["response"]["trace_id"] = "trace"
                response["response"]["error"] = {
                    "code": status,
                    "message": "Check original task",
                }
            result = subprocess.run(
                ["node", "-e", EVALUATOR],
                check=True,
                capture_output=True,
                text=True,
                input=json.dumps(
                    {
                        "taskId": "saved",
                        "body": response,
                        "communication": read("retrieve-communication.json"),
                    }
                ),
            )
            output = json.loads(result.stdout)
            self.assertEqual(
                output["status"], "pending" if status == "processing" else status
            )
            self.assertFalse(output["success"])
            self.assertEqual(output["audio_urls"], urls)
            if status == "submission_unknown":
                self.assertEqual(output["task_id"], "saved")
                self.assertEqual(output["trace_id"], "trace")
                self.assertEqual(output["error_code"], "submission_unknown")
                self.assertEqual(output["error_message"], "Check original task")
