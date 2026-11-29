"""Verify the standalone Make apps' request and result contracts offline."""

import json
import unittest
from pathlib import Path

from make_iml_fixture import evaluate_task

APPS = Path(__file__).resolve().parents[2] / "examples/make"
VIDEO = "https://example.com/veo.mp4"


def read(app, filename):
    return json.loads((APPS / app / filename).read_text())


class MakeVeoTests(unittest.TestCase):
    def test_generation_is_asynchronous_and_preserves_input_frame_order(self):
        for filename, mode in [
            ("generate-communication.json", "text2video"),
            ("animate-communication.json", "image2video"),
        ]:
            with self.subTest(mode=mode):
                request = read("veo", filename)
                self.assertEqual(
                    (request["method"], request["url"]), ("POST", "/veo/videos")
                )
                self.assertEqual(request["body"]["action"], mode)
                self.assertIs(request["body"]["async"], True)
                self.assertNotIn("repeat", request)
                self.assertEqual(
                    request["body"].get("image_urls"),
                    "{{parameters.image_urls}}" if mode == "image2video" else None,
                )
                self.assertEqual(request["response"]["output"]["status"], "pending")

    def test_lookup_emits_only_a_same_id_completed_video(self):
        request = read("veo", "task-communication.json")
        self.assertEqual(request["url"], "/veo/tasks")
        self.assertEqual(
            request["body"], {"action": "retrieve", "id": "{{parameters.task_id}}"}
        )
        task = {"id": "same-task", "trace_id": "test-trace"}
        pending = evaluate_task(request, task)
        self.assertEqual((pending["status"], pending["video_url"]), ("pending", ""))
        failed = evaluate_task(
            request,
            {
                **task,
                "finished_at": 1,
                "response": {"success": False, "error": {"code": "test_error"}},
            },
        )
        self.assertEqual(
            (failed["status"], failed["video_url"], failed["error_code"]),
            ("failed", "", "test_error"),
        )
        completed_task = {
            **task,
            "finished_at": 1,
            "response": {
                "task_id": "same-task",
                "success": True,
                "data": [{"state": "succeeded", "id": "video-id", "video_url": VIDEO}],
            },
        }
        self.assertEqual(
            evaluate_task(request, completed_task),
            {
                "task_id": "same-task",
                "status": "succeeded",
                "success": True,
                "trace_id": "test-trace",
                "video_id": "video-id",
                "video_url": VIDEO,
                "error_code": "",
            },
        )
        self.assertEqual(
            evaluate_task(request, completed_task, task_id="other-task"),
            {"rejected": True},
        )


class MakeSerpTests(unittest.TestCase):
    def test_native_search_requests_one_page_and_maps_results_by_type(self):
        request = read("serp", "search-communication.json")
        self.assertEqual((request["method"], request["url"]), ("POST", "/serp/google"))
        self.assertNotIn("repeat", request)
        self.assertNotIn("pagination", request)
        fields = {
            field["name"]: field for field in read("serp", "search-parameters.json")
        }
        self.assertEqual(
            {option["value"] for option in fields["type"]["options"]},
            {"search", "images", "news", "maps", "places", "videos"},
        )
        self.assertEqual(fields["page"]["default"], 1)
        self.assertEqual(fields["number"]["default"], 10)
        interface = {
            field["name"]: field for field in read("serp", "search-interface.json")
        }
        output = request["response"]["output"]
        self.assertEqual(set(output), set(interface))
        for key in ("organic", "images", "news", "maps", "places", "videos"):
            self.assertEqual(interface[key]["type"], "array")
            self.assertEqual(output[key], "{{ifempty(body." + key + ", emptyarray)}}")
