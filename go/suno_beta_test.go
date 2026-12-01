package acedatacloud

import (
	"context"
	"encoding/json"
	"fmt"
	"net/http"
	"net/http/httptest"
	"reflect"
	"testing"
)

func TestSunoBetaProjectsPreserveCallerKeyAndTask(t *testing.T) {
	srv := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		var body map[string]any
		if err := json.NewDecoder(r.Body).Decode(&body); err != nil {
			t.Errorf("decode request: %v", err)
		}
		if r.Method != http.MethodPost || r.Header.Get("Authorization") != "Bearer fixture" {
			t.Errorf("unexpected authentication or method")
		}
		var want map[string]any
		var key, response string
		switch body["action"] {
		case "create":
			want = map[string]any{"action": "create", "title": "Fixture"}
			key = "caller-project-key"
			response = `{"success":true,"data":{"id":"project"}}`
		case "retrieve":
			if r.URL.Path == "/suno/tasks" {
				want = map[string]any{"action": "retrieve", "id": "original-task"}
				response = `{"id":"original-task","finished_at":10,"response":{"success":true}}`
			} else {
				want = map[string]any{"action": "retrieve", "id": "project"}
				response = `{"success":true,"data":{"id":"project"}}`
			}
		case "add_track":
			want = map[string]any{"action": "add_track", "id": "project", "version_id": "revision", "audio_id": "audio", "gain": 0.0, "async": false}
			key = "caller-track-key"
			response = `{"task_id":"original-task","trace_id":"trace-fixture"}`
		}
		if !reflect.DeepEqual(body, want) || r.Header.Get("Idempotency-Key") != key {
			t.Errorf("unexpected %s request body or idempotency header: %#v", r.URL.Path, body)
		}
		if r.URL.Path != "/suno/projects" && r.URL.Path != "/suno/tasks" {
			t.Errorf("unexpected route %s", r.URL.Path)
		}
		w.Header().Set("Content-Type", "application/json")
		fmt.Fprint(w, response)
	}))
	defer srv.Close()
	client, err := NewClient(WithAPIToken("fixture"), WithBaseURL(srv.URL))
	if err != nil {
		t.Fatal(err)
	}
	ctx := context.Background()
	if _, err := client.Suno().CreateProject(ctx, SunoCreateProjectRequest{Title: "Fixture", IdempotencyKey: "   "}); err == nil {
		t.Fatal("expected missing key to fail before transport")
	}
	if value, err := client.Suno().CreateProject(ctx, SunoCreateProjectRequest{Title: "Fixture", IdempotencyKey: "caller-project-key"}); err != nil || value["success"] != true {
		t.Fatalf("expected successful project acknowledgement: %#v %v", value, err)
	}
	if value, err := client.Suno().GetProject(ctx, SunoGetProjectRequest{ID: "project"}); err != nil || value["success"] != true {
		t.Fatalf("expected keyless project retrieval: %#v %v", value, err)
	}
	zero, async := 0.0, false
	task, err := client.Suno().AddProjectTrack(ctx, SunoAddProjectTrackRequest{
		ID: "project", VersionID: "revision", AudioID: "audio", Gain: &zero, Async: &async, IdempotencyKey: "caller-track-key",
	})
	if err != nil || task.ID != "original-task" {
		t.Fatalf("expected original task: %#v %v", task, err)
	}
	value, err := task.Wait(ctx, 0, 0)
	if err != nil || value["id"] != "original-task" || !task.Done() {
		t.Fatalf("expected terminal project task: %#v %v", value, err)
	}
}

func TestSunoBetaCustomModelKeepsModelAndTrainingIDs(t *testing.T) {
	clips := []string{
		"https://example.test/clip-1.mp3", "https://example.test/clip-2.mp3",
		"https://example.test/clip-3.mp3", "https://example.test/clip-4.mp3",
		"https://example.test/clip-5.mp3", "https://example.test/clip-6.mp3",
	}
	srv := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		var body map[string]any
		if err := json.NewDecoder(r.Body).Decode(&body); err != nil {
			t.Errorf("decode request: %v", err)
		}
		if r.Method != http.MethodPost || r.URL.Path != "/suno/custom-models" || r.Header.Get("Authorization") != "Bearer fixture" {
			t.Errorf("unexpected authentication, method, or route")
		}
		w.Header().Set("Content-Type", "application/json")
		switch body["action"] {
		case "create":
			expectedClips := make([]any, len(clips))
			for index, clip := range clips {
				expectedClips[index] = clip
			}
			want := map[string]any{"action": "create", "name": "Fixture", "audio_urls": expectedClips}
			if r.Header.Get("Idempotency-Key") != "caller-model-key" || !reflect.DeepEqual(body, want) {
				t.Errorf("unexpected model creation request: %#v", body)
			}
			fmt.Fprint(w, `{"success":true,"id":"model","task_id":"training","status":"queued"}`)
		case "generate":
			want := map[string]any{"action": "generate", "id": "model", "title": "Fixture", "instrumental": false}
			if !reflect.DeepEqual(body, want) {
				t.Errorf("unexpected custom generation request: %#v", body)
			}
			fmt.Fprint(w, `{"task_id":"song","trace_id":"trace-fixture"}`)
		default:
			t.Errorf("unexpected action: %#v", body["action"])
			w.WriteHeader(http.StatusBadRequest)
		}
	}))
	defer srv.Close()
	client, err := NewClient(WithAPIToken("fixture"), WithBaseURL(srv.URL))
	if err != nil {
		t.Fatal(err)
	}
	ctx := context.Background()
	value, err := client.Suno().CreateCustomModel(ctx, SunoCreateCustomModelRequest{
		Name: "Fixture", AudioURLs: clips, IdempotencyKey: "caller-model-key",
	})
	if err != nil || value["id"] != "model" || value["task_id"] != "training" {
		t.Fatalf("expected separate model and training IDs: %#v %v", value, err)
	}
	instrumental := false
	handle, err := client.Suno().GenerateWithCustomModel(ctx, SunoGenerateWithCustomModelRequest{
		ID: "model", Title: "Fixture", Instrumental: &instrumental,
	})
	if err != nil || handle.ID != "song" {
		t.Fatalf("expected generated song task ID: %#v %v", handle, err)
	}
}
