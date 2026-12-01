package acedatacloud_test

import (
	"context"
	"encoding/json"
	"errors"
	"fmt"
	"net/http"
	"net/http/httptest"
	"reflect"
	"sync/atomic"
	"testing"
	"time"

	acedatacloud "github.com/AceDataCloud/SDK/go"
)

func TestWebExtratorExtractSynchronous(t *testing.T) {
	const target = "https://example.test/article"
	var requests atomic.Int32
	srv := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		requests.Add(1)
		var body map[string]any
		if err := json.NewDecoder(r.Body).Decode(&body); err != nil {
			t.Errorf("decode request: %v", err)
		}
		want := map[string]any{
			"url": target, "expected_type": "article", "enable_llm": false,
			"wait_until": "domcontentloaded", "timeout": 8.0, "delay": 0.0,
			"wait_for_selector": "main", "block_resources": []any{}, "user_agent": "fixture-browser",
			"headers": map[string]any{"Accept-Language": "en"},
			"cookies": []any{map[string]any{
				"name": "preference", "value": "fixture", "domain": "example.test", "path": "/",
				"expires": 1234.5, "httpOnly": false, "secure": true, "sameSite": "Lax",
			}},
			"async": false, "bypass_cache": false, "cache_ttl_seconds": 0.0,
		}
		if r.Method != http.MethodPost || r.URL.Path != "/webextrator/extract" || r.Header.Get("Authorization") != "Bearer fixture-token" {
			t.Errorf("unexpected route or authorization: %s %s", r.Method, r.URL.Path)
		}
		if !reflect.DeepEqual(body, want) {
			t.Errorf("extract request = %#v, want %#v", body, want)
		}
		w.Header().Set("Content-Type", "application/json")
		fmt.Fprint(w, `{"success":true,"task_id":"extract-task","finished_at":1234.5,"data":{"kind":"extract","markdown":"Fixture text"}}`)
	}))
	defer srv.Close()
	client, err := acedatacloud.NewClient(acedatacloud.WithAPIToken("fixture-token"), acedatacloud.WithBaseURL(srv.URL), acedatacloud.WithMaxRetries(0))
	if err != nil {
		t.Fatal(err)
	}
	explicitFalse, explicitTrue := false, true
	zero, timeout := 0, 8
	expires := 1234.5
	blockNone := []acedatacloud.WebExtratorResourceType{}
	handle, err := client.WebExtrator().Extract(context.Background(), acedatacloud.WebExtratorExtractRequest{
		URL: target, ExpectedType: acedatacloud.WebExtratorContentArticle, EnableLLM: &explicitFalse,
		WebExtratorOptions: acedatacloud.WebExtratorOptions{
			WaitUntil: acedatacloud.WebExtratorWaitDOMContentLoaded, Timeout: &timeout, Delay: &zero,
			WaitForSelector: "main", BlockResources: &blockNone, UserAgent: "fixture-browser",
			Headers: map[string]string{"Accept-Language": "en"},
			Cookies: []acedatacloud.WebExtratorCookie{{
				Name: "preference", Value: "fixture", Domain: "example.test", Path: "/",
				Expires: &expires, HTTPOnly: &explicitFalse, Secure: &explicitTrue, SameSite: acedatacloud.WebExtratorSameSiteLax,
			}},
			Async: &explicitFalse, BypassCache: &explicitFalse, CacheTTLSeconds: &zero,
		},
	})
	if err != nil {
		t.Fatal(err)
	}
	if handle.ID != "extract-task" || !handle.Done() {
		t.Fatalf("expected completed extraction, got %v", handle.Result())
	}
	result, err := handle.Wait(context.Background(), time.Millisecond, time.Second)
	if err != nil {
		t.Fatal(err)
	}
	response, _ := result["response"].(map[string]any)
	data, _ := response["data"].(map[string]any)
	if data["markdown"] != "Fixture text" || requests.Load() != 1 {
		t.Fatalf("expected synchronous markdown without task polling, got %v after %d requests", result, requests.Load())
	}
}

func TestWebExtratorRenderWithCallbackAndTask(t *testing.T) {
	const target = "https://example.test/page"
	const callback = "https://example.test/callback"
	var submissions, lookups atomic.Int32
	srv := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		var body map[string]any
		if err := json.NewDecoder(r.Body).Decode(&body); err != nil {
			t.Errorf("decode request: %v", err)
		}
		if r.Method != http.MethodPost || r.Header.Get("Authorization") != "Bearer fixture-token" {
			t.Error("expected an authenticated POST")
		}
		w.Header().Set("Content-Type", "application/json")
		switch r.URL.Path {
		case "/webextrator/render":
			submissions.Add(1)
			want := map[string]any{"url": target, "callback_url": callback}
			if !reflect.DeepEqual(want, body) {
				t.Errorf("render request = %#v, want %#v", body, want)
			}
			fmt.Fprint(w, `{"success":true,"task_id":"render-original-task","trace_id":"render-trace","started_at":1233.5}`)
		case "/webextrator/tasks":
			want := map[string]any{"action": "retrieve", "id": "render-original-task"}
			if !reflect.DeepEqual(want, body) {
				t.Errorf("task request = %#v, want %#v", body, want)
			}
			if lookups.Add(1) == 1 {
				fmt.Fprint(w, `{"id":"render-original-task","finished_at":null,"response":null}`)
				return
			}
			fmt.Fprint(w, `{"id":"render-original-task","finished_at":1234.5,"response":{"success":true,"data":{"kind":"render","html":"<p>Fixture</p>"}}}`)
		default:
			t.Errorf("unexpected route %s", r.URL.Path)
			w.WriteHeader(http.StatusNotFound)
		}
	}))
	defer srv.Close()
	client, err := acedatacloud.NewClient(acedatacloud.WithAPIToken("fixture-token"), acedatacloud.WithBaseURL(srv.URL), acedatacloud.WithMaxRetries(0))
	if err != nil {
		t.Fatal(err)
	}
	ctx := context.Background()
	handle, err := client.WebExtrator().Render(ctx, acedatacloud.WebExtratorRenderRequest{
		URL: target, WebExtratorOptions: acedatacloud.WebExtratorOptions{CallbackURL: callback},
	})
	if err != nil {
		t.Fatal(err)
	}
	if handle.ID != "render-original-task" || handle.Done() {
		t.Fatalf("expected pending handle for the original task, got %#v", handle)
	}
	result, err := handle.Wait(ctx, time.Millisecond, time.Second)
	if err != nil {
		t.Fatal(err)
	}
	response, _ := result["response"].(map[string]any)
	data, _ := response["data"].(map[string]any)
	if data["html"] != "<p>Fixture</p>" || submissions.Load() != 1 || lookups.Load() != 2 {
		t.Fatalf("expected response from the original render after one submission and two queries, got %v (%d/%d)", result, submissions.Load(), lookups.Load())
	}
}

func TestWebExtratorMethodsRequireURL(t *testing.T) {
	srv := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, _ *http.Request) {
		t.Error("missing URL reached the transport")
		w.WriteHeader(http.StatusBadRequest)
	}))
	defer srv.Close()
	client, err := acedatacloud.NewClient(acedatacloud.WithAPIToken("fixture-token"), acedatacloud.WithBaseURL(srv.URL), acedatacloud.WithMaxRetries(0))
	if err != nil {
		t.Fatal(err)
	}
	ctx := context.Background()
	_, extractErr := client.WebExtrator().Extract(ctx, acedatacloud.WebExtratorExtractRequest{})
	_, renderErr := client.WebExtrator().Render(ctx, acedatacloud.WebExtratorRenderRequest{})
	for operation, err := range map[string]error{"extract": extractErr, "render": renderErr} {
		var invalid *acedatacloud.ValidationError
		if !errors.As(err, &invalid) {
			t.Errorf("%s: expected a ValidationError for missing URL, got %v", operation, err)
		}
	}
}
