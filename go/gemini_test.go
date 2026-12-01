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
