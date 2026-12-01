package acedatacloud

import (
	"context"
	"encoding/json"
	"fmt"
	"net/http"
	"net/http/httptest"
	"reflect"
	"testing"
	"time"
)

func TestVeoVideoAndTask(t *testing.T) {
	ctx := context.Background()
	frames := []string{"https://example.test/first.png", "https://example.test/last.png"}
	translation := false
	var paths []string
	srv := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		paths = append(paths, r.URL.Path)
		var body map[string]any
		if err := json.NewDecoder(r.Body).Decode(&body); err != nil {
			t.Errorf("decode request: %v", err)
		}
		if r.Method != http.MethodPost || r.Header.Get("Authorization") != "Bearer fixture-token" {
			t.Error("expected an authenticated POST")
		}
		w.Header().Set("Content-Type", "application/json")
		switch r.URL.Path {
		case "/veo/videos":
			want := map[string]any{
				"action": "image2video", "model": "veo31-fast", "prompt": "Move slowly",
				"image_urls": []any{frames[0], frames[1]}, "aspect_ratio": "16:9",
				"resolution": "1080p", "translation": false, "async": true,
			}
			if !reflect.DeepEqual(body, want) {
				t.Errorf("video body = %#v, want %#v", body, want)
			}
			fmt.Fprint(w, `{"success":true,"task_id":"veo-original-task"}`)
		case "/veo/tasks":
			if !reflect.DeepEqual(body, map[string]any{"action": "retrieve", "id": "veo-original-task"}) {
				t.Errorf("wrong task body: %#v", body)
			}
			fmt.Fprint(w, `{"status":"succeeded","response":{"video_url":"https://example.test/out.mp4"}}`)
		default:
			t.Errorf("unexpected route: %s", r.URL.Path)
			w.WriteHeader(http.StatusNotFound)
		}
	}))
	defer srv.Close()
	client, err := NewClient(WithAPIToken("fixture-token"), WithBaseURL(srv.URL), WithMaxRetries(0))
	if err != nil {
		t.Fatal(err)
	}
	handle, err := client.Veo().Generate(ctx, VeoGenerateRequest{
		Action: VeoActionImageToVideo, Model: VeoModel31Fast, Prompt: "Move slowly", ImageURLs: frames,
		AspectRatio: VeoAspectRatioLandscape, Resolution: VeoResolution1080p, Translation: &translation,
	})
	if err != nil || handle == nil || handle.ID != "veo-original-task" || handle.Done() {
		t.Fatalf("expected original task handle, got %#v %v", handle, err)
	}
	if _, err := handle.Wait(ctx, time.Millisecond, time.Second); err != nil {
		t.Fatal(err)
	}
	if !handle.Done() || !reflect.DeepEqual(handle.URLs(), []string{"https://example.test/out.mp4"}) {
		t.Fatalf("expected completed video, got %#v", handle.Result())
	}
	if !reflect.DeepEqual(paths, []string{"/veo/videos", "/veo/tasks"}) {
		t.Fatalf("expected one submission and one original task query, got %v", paths)
	}
}

func TestVeoGet1080pSynchronous(t *testing.T) {
	srv := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		var body map[string]any
		if err := json.NewDecoder(r.Body).Decode(&body); err != nil {
			t.Errorf("decode request: %v", err)
		}
		want := map[string]any{"action": "get1080p", "video_id": "original-video", "async": false}
		if r.URL.Path != "/veo/videos" || !reflect.DeepEqual(body, want) {
			t.Errorf("unexpected request: %s %#v", r.URL.Path, body)
		}
		w.Header().Set("Content-Type", "application/json")
		fmt.Fprint(w, `{"success":true,"video_url":"https://example.test/1080p.mp4"}`)
	}))
	defer srv.Close()
	client, err := NewClient(WithAPIToken("fixture-token"), WithBaseURL(srv.URL), WithMaxRetries(0))
	if err != nil {
		t.Fatal(err)
	}
	async := false
	handle, err := client.Veo().Generate(context.Background(), VeoGenerateRequest{
		Action: VeoActionGet1080p, VideoID: "original-video", Async: &async,
	})
	if err != nil || handle == nil || !handle.Done() {
		t.Fatalf("expected a completed handle, got %#v %v", handle, err)
	}
	if _, err := handle.Wait(context.Background(), time.Millisecond, time.Second); err != nil {
		t.Fatal(err)
	}
}
