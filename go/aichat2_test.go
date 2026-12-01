package acedatacloud_test

import (
	"context"
	"encoding/json"
	"errors"
	"io"
	"net/http"
	"net/http/httptest"
	"reflect"
	"testing"

	acedatacloud "github.com/AceDataCloud/SDK/go"
)

func TestAiChatV2JSONAndStream(t *testing.T) {
	const conversationID = "original-v2"
	srv := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		if r.Method != http.MethodPost || r.URL.Path != "/aichat2/conversations" || r.Header.Get("Authorization") != "Bearer fixture-token" {
			t.Errorf("unexpected request: %s %s", r.Method, r.URL.Path)
		}
		var body map[string]any
		if err := json.NewDecoder(r.Body).Decode(&body); err != nil {
			t.Errorf("decode request: %v", err)
		}
		w.Header().Set("Content-Type", "application/json")
		switch {
		case r.Header.Get("Accept") == "text/event-stream":
			want := map[string]any{"model": "gpt-4.1", "message": "stream fixture"}
			if !reflect.DeepEqual(body, want) {
				t.Errorf("SSE body = %#v, want %#v", body, want)
			}
			w.Header().Set("Content-Type", "text/event-stream")
			_, _ = io.WriteString(w, "data: {\"type\":\"text_delta\",\"delta\":\"fixture\"}\n\ndata: {\"type\":\"finished\"}\n\ndata: [DONE]\n\n")
		case body["action"] == "retrieve":
			want := map[string]any{"action": "retrieve", "id": conversationID}
			if !reflect.DeepEqual(body, want) {
				t.Errorf("retrieve body = %#v, want %#v", body, want)
			}
			_, _ = io.WriteString(w, `{"answer":"fixture"}`)
		default:
			want := map[string]any{
				"model": "gpt-4.1", "async": true, "stateful": false, "allowed_mcp_servers": []any{},
				"message": []any{
					map[string]any{"type": "text", "text": "fixture"},
					map[string]any{"type": "image_url", "image_url": map[string]any{"url": "https://example.test/a"}},
				},
			}
			if !reflect.DeepEqual(body, want) {
				t.Errorf("submit body = %#v, want %#v", body, want)
			}
			_, _ = io.WriteString(w, `{"id":"original-v2"}`)
		}
	}))
	defer srv.Close()
	client, err := acedatacloud.NewClient(acedatacloud.WithAPIToken("fixture-token"), acedatacloud.WithBaseURL(srv.URL))
	if err != nil {
		t.Fatal(err)
	}
	ctx := context.Background()
	enabled, disabled := true, false
	allowed := []string{}
	started, err := client.AiChatV2().Create(ctx, acedatacloud.AiChatV2Request{
		Model: "gpt-4.1", Async: &enabled, Stateful: &disabled, AllowedMCPServers: &allowed,
		Message: acedatacloud.AiChatV2Parts{
			{Type: "text", Text: "fixture"},
			{Type: "image_url", ImageURL: &acedatacloud.AiChatV2Attachment{URL: "https://example.test/a"}},
		},
	})
	if err != nil || started["id"] != conversationID {
		t.Fatalf("start response = %#v, error = %v", started, err)
	}
	result, err := client.AiChatV2().Create(ctx, acedatacloud.AiChatV2Request{
		Action: acedatacloud.AiChatV2ActionRetrieve, ID: started["id"].(string),
	})
	if err != nil || result["answer"] != "fixture" {
		t.Fatalf("retrieve response = %#v, error = %v", result, err)
	}
	events, errs := client.AiChatV2().CreateStream(ctx, acedatacloud.AiChatV2Request{
		Model: "gpt-4.1", Message: acedatacloud.AiChatV2Text("stream fixture"),
	})
	var observed []map[string]any
	for event := range events {
		observed = append(observed, event)
	}
	if err := <-errs; err != nil {
		t.Fatal(err)
	}
	want := []map[string]any{{"type": "text_delta", "delta": "fixture"}, {"type": "finished"}}
	if !reflect.DeepEqual(observed, want) {
		t.Fatalf("events = %#v, want %#v", observed, want)
	}
}

func TestAiChatV2StreamPropagatesCancellation(t *testing.T) {
	srv := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		t.Error("an already cancelled context reached the server")
	}))
	defer srv.Close()
	client, err := acedatacloud.NewClient(acedatacloud.WithAPIToken("fixture-token"), acedatacloud.WithBaseURL(srv.URL))
	if err != nil {
		t.Fatal(err)
	}
	ctx, cancel := context.WithCancel(context.Background())
	cancel()
	events, errs := client.AiChatV2().CreateStream(ctx, acedatacloud.AiChatV2Request{Model: "gpt-4.1", Question: "fixture"})
	if _, ok := <-events; ok {
		t.Fatal("cancelled call yielded a stream event")
	}
	if err := <-errs; !errors.Is(err, context.Canceled) {
		t.Fatalf("stream error = %v, want context cancellation", err)
	}
}
