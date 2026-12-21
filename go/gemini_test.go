package acedatacloud_test

import (
	"context"
	"errors"
	"net/http"
	"testing"
	"time"

	sdk "github.com/AceDataCloud/SDK/go"
)

const geminiFixtureBody = `{
  "contents":[{"role":"user","parts":[{"text":"Describe this image."},{"fileData":{"mimeType":"image/png","fileUri":"https://example.test/image.png"}}]}],
  "systemInstruction":{"parts":[{"text":"Keep it brief."}]},
  "generationConfig":{"temperature":0,"thinkingConfig":{"includeThoughts":false}},
  "safetySettings":[],"tools":[{"functionDeclarations":[{"name":"fixture_tool"}]}],
  "toolConfig":{"functionCallingConfig":{"mode":"AUTO"}}
}`

const geminiFixtureCandidate = `{"candidates":[{"content":{"role":"model","parts":[{"text":"A paper boat."}]},"finishReason":"STOP"}]}`
const geminiFixtureUsage = `{"candidates":null,"usageMetadata":{"promptTokenCount":12,"candidatesTokenCount":4}}`

func TestGeminiNativeContract(t *testing.T) {
	client := publicContractClient(t, func(w http.ResponseWriter, r *http.Request) {
		if r.Method != http.MethodPost || r.Header.Get("x-goog-api-key") != "" {
			t.Errorf("unexpected Gemini request: %s %s", r.Method, r.URL)
		}
		assertPublicJSON(t, r, geminiFixtureBody)
		switch r.URL.Path {
		case "/v1/models/gemini-4-argon:generateContent":
			if r.URL.RawQuery != "" {
				t.Errorf("unexpected JSON request query: %s", r.URL.RawQuery)
			}
			_, _ = w.Write([]byte(geminiFixtureCandidate))
		case "/v1/models/gemini-4-argon:streamGenerateContent":
			if r.URL.RawQuery != "alt=sse" || r.Header.Get("Accept") != "text/event-stream" {
				t.Errorf("unexpected stream request: %s, Accept=%s", r.URL, r.Header.Get("Accept"))
			}
			w.Header().Set("Content-Type", "text/event-stream")
			_, _ = w.Write([]byte(": keep-alive\n\ndata: " + geminiFixtureCandidate + "\n\ndata: " + geminiFixtureUsage + "\n\n"))
		default:
			t.Errorf("unexpected path: %s", r.URL.Path)
			w.WriteHeader(http.StatusNotFound)
		}
	})
	req := sdk.GeminiGenerateContentRequest{
		Model: "gemini-4-argon",
		Contents: []map[string]any{{"role": "user", "parts": []map[string]any{
			{"text": "Describe this image."}, {"fileData": map[string]any{"mimeType": "image/png", "fileUri": "https://example.test/image.png"}},
		}}},
		SystemInstruction: map[string]any{"parts": []map[string]any{{"text": "Keep it brief."}}},
		GenerationConfig:  map[string]any{"temperature": 0, "thinkingConfig": map[string]any{"includeThoughts": false}},
		SafetySettings:    []map[string]any{},
		Tools:             []map[string]any{{"functionDeclarations": []map[string]any{{"name": "fixture_tool"}}}},
		ToolConfig:        map[string]any{"functionCallingConfig": map[string]any{"mode": "AUTO"}},
		Extra:             map[string]any{"model": "ignored-body-model", "contents": []map[string]any{}},
	}
	ctx := context.Background()
	result, err := client.Gemini().GenerateContent(ctx, req)
	if err != nil || len(result["candidates"].([]any)) != 1 {
		t.Fatalf("generate = %v, error = %v", result, err)
	}
	frames, streamErrors := client.Gemini().StreamGenerateContent(ctx, req)
	var events []map[string]any
	for frame := range frames {
		events = append(events, frame)
	}
	if err := <-streamErrors; err != nil {
		t.Fatal(err)
	}
	if len(events) != 2 || events[1]["candidates"] != nil || events[1]["usageMetadata"] == nil {
		t.Fatalf("events = %v", events)
	}
}

func TestGeminiNativeImageContract(t *testing.T) {
	for _, tc := range []struct{ model, size string }{
		{"gemini-3.1-flash-lite-image", "1024px"},
		{"gemini-nano-banana-2.1", "4K"},
		{"gemini-nano-banana-3", "8K"},
	} {
		t.Run(tc.model, func(t *testing.T) {
			client := publicContractClient(t, func(w http.ResponseWriter, r *http.Request) {
				if r.Method != http.MethodPost || r.URL.RequestURI() != "/v1/models/"+tc.model+":generateContent" {
					t.Errorf("unexpected image request: %s %s", r.Method, r.URL)
				}
				assertPublicJSON(t, r, `{
					"contents":[{"role":"user","parts":[{"text":"Make the mug blue."},{"inlineData":{"mimeType":"image/png","data":"aW5wdXQ="}}]}],
					"generationConfig":{"responseModalities":["IMAGE"],"imageConfig":{"imageSize":"`+tc.size+`"}}
				}`)
				_, _ = w.Write([]byte(`{"candidates":[{"content":{"parts":[{"inlineData":{"mimeType":"image/png","data":"b3V0cHV0"},"thoughtSignature":"Zml4dHVyZQ=="}]}}]}`))
			})
			result, err := client.Gemini().GenerateContent(context.Background(), sdk.GeminiGenerateContentRequest{
				Model: tc.model,
				Contents: []map[string]any{{"role": "user", "parts": []map[string]any{
					{"text": "Make the mug blue."},
					{"inlineData": map[string]any{"mimeType": "image/png", "data": "aW5wdXQ="}},
				}}},
				GenerationConfig: map[string]any{
					"responseModalities": []string{"IMAGE"}, "imageConfig": map[string]any{"imageSize": tc.size},
				},
			})
			if err != nil {
				t.Fatal(err)
			}
			candidate := result["candidates"].([]any)[0].(map[string]any)
			part := candidate["content"].(map[string]any)["parts"].([]any)[0].(map[string]any)
			image := part["inlineData"].(map[string]any)
			if image["mimeType"] != "image/png" || image["data"] != "b3V0cHV0" || part["thoughtSignature"] != "Zml4dHVyZQ==" {
				t.Fatalf("unexpected image part: %v", part)
			}
		})
	}
}

func TestOmniVideoOriginalTask(t *testing.T) {
	for _, generationType := range []string{"frame", "reference", "edit", "extend"} {
		t.Run(generationType, func(t *testing.T) {
			queries := 0
			client := publicContractClient(t, func(w http.ResponseWriter, r *http.Request) {
				switch r.URL.Path {
				case "/gemini/videos":
					if generationType == "edit" {
						assertPublicJSON(t, r, `{"model":"omni-1.2-flash","prompt":"Fixture","async":true,"resolution":"4K","generation_type":"edit","video_urls":["https://example.test/input.mp4"]}`)
					} else if generationType == "extend" {
						assertPublicJSON(t, r, `{"model":"omni-1.2-flash","prompt":"Fixture","async":true,"resolution":"4K","duration":3,"generation_type":"extend","video_urls":["https://example.test/input.mp4"]}`)
					} else {
						assertPublicJSON(t, r, `{"model":"omni-1.2-flash","prompt":"Fixture","async":true,"resolution":"4K","duration":3,"generation_type":"`+generationType+`","image_urls":["https://example.test/frame.png"]}`)
					}
					_, _ = w.Write([]byte(`{"task_id":"omni-task"}`))
				case "/gemini/tasks":
					assertPublicJSON(t, r, `{"action":"retrieve","id":"omni-task"}`)
					queries++
					if queries == 1 {
						_, _ = w.Write([]byte(`{"id":"omni-task","response":{"data":[{"state":"pending","video_url":null}]}}`))
					} else {
						_, _ = w.Write([]byte(`{"id":"omni-task","response":{"success":true,"data":[{"state":"succeeded","video_url":"https://example.test/out.mp4"}]}}`))
					}
				default:
					t.Errorf("unexpected route: %s", r.URL.Path)
				}
			})
			extra := map[string]any{"resolution": "4K", "generation_type": generationType}
			if generationType != "edit" {
				extra["duration"] = 3
			}
			if generationType == "edit" || generationType == "extend" {
				extra["video_urls"] = []string{"https://example.test/input.mp4"}
			} else {
				extra["image_urls"] = []string{"https://example.test/frame.png"}
			}
			ctx := context.Background()
			handle, _, err := client.Video().Generate(ctx, sdk.VideoGenerateRequest{
				Provider: "gemini", Model: "omni-1.2-flash", Prompt: "Fixture", Async: true, Extra: extra,
			})
			if err != nil || handle == nil || handle.ID != "omni-task" {
				t.Fatalf("submission = %v, %v", handle, err)
			}
			if _, err := handle.Get(ctx); err != nil || handle.Done() {
				t.Fatalf("expected pending task: %v", err)
			}
			if _, err := handle.Get(ctx); err != nil || !handle.Done() || queries != 2 {
				t.Fatalf("expected completed original task: %v", err)
			}
			if urls := handle.URLs(); len(urls) != 1 || urls[0] != "https://example.test/out.mp4" {
				t.Fatalf("video URLs = %v", urls)
			}
		})
	}
}

func TestGeminiNativeStreamHonorsCancellation(t *testing.T) {
	client := publicContractClient(t, func(w http.ResponseWriter, r *http.Request) {
		w.Header().Set("Content-Type", "text/event-stream")
		_, _ = w.Write([]byte("data: " + geminiFixtureCandidate + "\n\n"))
		w.(http.Flusher).Flush()
		<-r.Context().Done()
	})
	ctx, cancel := context.WithTimeout(context.Background(), 2*time.Second)
	defer cancel()
	frames, errs := client.Gemini().StreamGenerateContent(ctx, sdk.GeminiGenerateContentRequest{
		Model: "gemini-4-argon", Contents: []map[string]any{{"parts": []map[string]any{{"text": "fixture"}}}},
	})
	if _, ok := <-frames; !ok {
		t.Fatalf("no first frame: %v", <-errs)
	}
	cancel()
	for range frames {
	}
	if err := <-errs; !errors.Is(err, context.Canceled) {
		t.Fatalf("stream cancellation = %v", err)
	}
}
