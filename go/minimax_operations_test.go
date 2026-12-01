package acedatacloud_test

import (
	"context"
	"net/http"
	"sync/atomic"
	"testing"
	"time"

	sdk "github.com/AceDataCloud/SDK/go"
)

const minimaxPromptTask = `{"task":{"id":"prompt-fixture","task_type":"h3_context_ir","status":"succeeded","content":{"prompt":"Enhanced fixture prompt"}}}`

func TestMinimaxPromptEnhancementContract(t *testing.T) {
	for _, tc := range []struct {
		name  string
		async bool
		body  string
		calls int32
	}{
		{"synchronous", false, `{"model":"MiniMax-H3","content":[{"type":"text","text":"A paper boat"}],"duration":5,"ratio":"16:9","async":false}`, 1},
		{"asynchronous", true, `{"model":"MiniMax-H3","content":[{"type":"text","text":"A paper boat"}],"duration":5,"ratio":"16:9","async":true}`, 2},
	} {
		t.Run(tc.name, func(t *testing.T) {
			var calls atomic.Int32
			client := publicContractClient(t, func(w http.ResponseWriter, r *http.Request) {
				calls.Add(1)
				if r.Method != http.MethodPost {
					t.Errorf("unexpected method: %s", r.Method)
				}
				switch r.URL.Path {
				case "/minimax/prompt-enhancement":
					assertPublicJSON(t, r, tc.body)
					if tc.async {
						_, _ = w.Write([]byte(`{"task_id":"prompt-fixture"}`))
						return
					}
					_, _ = w.Write([]byte(minimaxPromptTask))
				case "/minimax/tasks":
					assertPublicJSON(t, r, `{"id":"prompt-fixture","action":"retrieve"}`)
					_, _ = w.Write([]byte(`{"response":` + minimaxPromptTask + `}`))
				default:
					t.Errorf("unexpected path: %s", r.URL.Path)
					w.WriteHeader(http.StatusNotFound)
				}
			})
			handle, err := client.Minimax().PromptEnhancement(context.Background(), sdk.MinimaxPromptEnhancementRequest{
				Model: "MiniMax-H3", Content: []map[string]any{{"type": "text", "text": "A paper boat"}},
				Duration: 5, Ratio: "16:9", Async: &tc.async,
			})
			if err != nil || handle.ID != "prompt-fixture" || handle.Done() == tc.async {
				t.Fatalf("submission handle = %#v, error = %v", handle, err)
			}
			result, err := handle.Wait(context.Background(), time.Millisecond, time.Second)
			if err != nil || !handle.Done() || len(handle.URLs()) != 0 || calls.Load() != tc.calls {
				t.Fatalf("result = %v, error = %v, requests = %d", result, err, calls.Load())
			}
			prompt := result["response"].(map[string]any)["task"].(map[string]any)["content"].(map[string]any)["prompt"]
			if prompt != "Enhanced fixture prompt" {
				t.Errorf("prompt = %v", prompt)
			}
		})
	}
}

func TestMinimaxRegenerateContract(t *testing.T) {
	for _, tc := range []struct {
		name string
		req  sdk.MinimaxRegenerateRequest
		body string
	}{
		{"completed task", sdk.MinimaxRegenerateRequest{Model: "MiniMax-H3", Resolution: "2K", SourceTaskID: "completed-768p"},
			`{"model":"MiniMax-H3","resolution":"2K","source_task_id":"completed-768p","aigc_watermark":false,"async":true}`},
		{"base video", sdk.MinimaxRegenerateRequest{
			Model: "MiniMax-H3", Resolution: "2K", AigcWatermark: true,
			Content: []map[string]any{
				{"type": "text", "text": "A paper boat"},
				{"type": "video_url", "role": "base_video", "video_url": map[string]any{"url": "https://example.test/base.mp4"}},
			}}, `{"model":"MiniMax-H3","resolution":"2K","content":[{"type":"text","text":"A paper boat"},{"type":"video_url","role":"base_video","video_url":{"url":"https://example.test/base.mp4"}}],"aigc_watermark":true,"async":true}`},
	} {
		t.Run(tc.name, func(t *testing.T) {
			var calls atomic.Int32
			client := publicContractClient(t, func(w http.ResponseWriter, r *http.Request) {
				calls.Add(1)
				if r.Method != http.MethodPost {
					t.Errorf("unexpected method: %s", r.Method)
				}
				switch r.URL.Path {
				case "/minimax/regenerate":
					assertPublicJSON(t, r, tc.body)
					_, _ = w.Write([]byte(`{"task_id":"new-2k"}`))
				case "/minimax/tasks":
					assertPublicJSON(t, r, `{"id":"new-2k","action":"retrieve"}`)
					_, _ = w.Write([]byte(`{"response":{"task":{"id":"new-2k","task_type":"regeneration","status":"succeeded","content":{"url":"https://example.test/result.mp4"}}}}`))
				default:
					t.Errorf("unexpected path: %s", r.URL.Path)
					w.WriteHeader(http.StatusNotFound)
				}
			})
			handle, err := client.Minimax().Regenerate(context.Background(), tc.req)
			if err != nil || handle.ID != "new-2k" || handle.Done() {
				t.Fatalf("submission handle = %#v, error = %v", handle, err)
			}
			result, err := handle.Wait(context.Background(), time.Millisecond, time.Second)
			urls := handle.URLs()
			if err != nil || !handle.Done() || len(urls) != 1 || urls[0] != "https://example.test/result.mp4" || calls.Load() != 2 {
				t.Fatalf("result = %v, error = %v, requests = %d", result, err, calls.Load())
			}
		})
	}
}
