package acedatacloud_test

import (
	"context"
	"encoding/json"
	"net/http"
	"net/http/httptest"
	"net/url"
	"reflect"
	"testing"

	sdk "github.com/AceDataCloud/SDK/go"
)

func publicContractClient(t *testing.T, fn http.HandlerFunc) *sdk.Client {
	t.Helper()
	server := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		if got := r.Header.Get("Authorization"); got != "Bearer fixture-key" {
			t.Errorf("unexpected Authorization: %q", got)
		}
		w.Header().Set("Content-Type", "application/json")
		fn(w, r)
	}))
	t.Cleanup(server.Close)
	client, err := sdk.NewClient(sdk.WithAPIToken("fixture-key"), sdk.WithBaseURL(server.URL), sdk.WithMaxRetries(0))
	if err != nil {
		t.Fatal(err)
	}
	return client
}

func assertPublicJSON(t *testing.T, r *http.Request, want string) {
	t.Helper()
	var expected, actual map[string]any
	if err := json.Unmarshal([]byte(want), &expected); err != nil {
		t.Error(err)
		return
	}
	if err := json.NewDecoder(r.Body).Decode(&actual); err != nil {
		t.Error(err)
		return
	}
	if !reflect.DeepEqual(actual, expected) {
		t.Errorf("body = %#v, want %#v", actual, expected)
	}
}

func TestOpenAIEmbeddingsPublicContract(t *testing.T) {
	dimensions := 3
	for _, tc := range []struct {
		name string
		req  sdk.OpenAIEmbeddingsRequest
		want string
	}{
		{"text", sdk.OpenAIEmbeddingsRequest{Model: "text-embedding-3-small", Input: "sample"},
			`{"model":"text-embedding-3-small","input":"sample"}`},
		{"text batch", sdk.OpenAIEmbeddingsRequest{Model: "text-embedding-3-large", Input: []string{"a", "b"}, EncodingFormat: "base64", Dimensions: &dimensions},
			`{"model":"text-embedding-3-large","input":["a","b"],"encoding_format":"base64","dimensions":3}`},
		{"tokens", sdk.OpenAIEmbeddingsRequest{Model: "text-embedding-3-small", Input: []int{0, 3}},
			`{"model":"text-embedding-3-small","input":[0,3]}`},
		{"token batch", sdk.OpenAIEmbeddingsRequest{Model: "text-embedding-3-small", Input: [][]int{{0, 3}, {4}}},
			`{"model":"text-embedding-3-small","input":[[0,3],[4]]}`},
	} {
		t.Run(tc.name, func(t *testing.T) {
			client := publicContractClient(t, func(w http.ResponseWriter, r *http.Request) {
				if r.Method != http.MethodPost || r.URL.Path != "/openai/embeddings" {
					t.Errorf("request = %s %s", r.Method, r.URL.Path)
				}
				assertPublicJSON(t, r, tc.want)
				var vector any = []float64{0.25, 0.125, 0.75}
				if tc.req.EncodingFormat == "base64" {
					vector = "AACAPgAAAD4AAEA/"
				}
				_ = json.NewEncoder(w).Encode(map[string]any{
					"object": "list", "model": tc.req.Model, "created": 1720000000,
					"data":  []map[string]any{{"index": 0, "object": "embedding", "embedding": vector}},
					"usage": map[string]any{"prompt_tokens": 1, "total_tokens": 1},
				})
			})
			result, err := client.OpenAI().Embeddings().Create(context.Background(), tc.req)
			if err != nil || result["object"] != "list" || result["model"] != tc.req.Model {
				t.Fatalf("result = %v, error = %v", result, err)
			}
			vector := result["data"].([]any)[0].(map[string]any)["embedding"]
			_, encoded := vector.(string)
			if encoded != (tc.req.EncodingFormat == "base64") {
				t.Errorf("unexpected embedding response type: %T", vector)
			}
		})
	}
}

func TestOpenAIImageTasksPublicContract(t *testing.T) {
	ctx := context.Background()
	const imageTaskID, originalTrace = "image-task-fixture", "my-trace-fixture"
	const complete = `{"id":"image-task-fixture","trace_id":"my-trace-fixture","type":"images_generations","created_at":1720000000,"finished_at":1720000001,"request":{},"response":{"data":[{"url":"https://example.test/fixture.png"}]}}`
	client := publicContractClient(t, func(w http.ResponseWriter, r *http.Request) {
		if r.Method != http.MethodPost {
			t.Errorf("method = %s", r.Method)
		}
		switch r.URL.Path {
		case "/openai/images/generations":
			assertPublicJSON(t, r, `{"model":"gpt-image-2.6-flare","prompt":"fixture","async":true,"trace_id":"my-trace-fixture"}`)
			_, _ = w.Write([]byte(`{"task_id":"image-task-fixture"}`))
		case "/openai/tasks":
			var body map[string]any
			if err := json.NewDecoder(r.Body).Decode(&body); err != nil {
				t.Error(err)
				w.WriteHeader(http.StatusBadRequest)
				return
			}
			wantID := map[string]any{"action": "retrieve", "id": imageTaskID}
			wantTrace := map[string]any{"action": "retrieve", "trace_id": originalTrace}
			wantBatch := map[string]any{
				"action": "retrieve_batch", "ids": []any{imageTaskID}, "trace_ids": []any{originalTrace},
				"application_id": "application-fixture", "user_id": "user-fixture", "type": "images_generations",
				"offset": float64(0), "limit": float64(2), "created_at_min": float64(0),
				"created_at_max": 1720000000.5, "count_mode": "exact",
			}
			switch {
			case reflect.DeepEqual(body, wantID), reflect.DeepEqual(body, wantTrace):
				_, _ = w.Write([]byte(complete))
			case reflect.DeepEqual(body, wantBatch):
				_, _ = w.Write([]byte(`{"items":[` + complete + `],"count":1,"has_more":false,"count_is_exact":true,"count_relation":"eq"}`))
			default:
				t.Errorf("unexpected task body: %#v", body)
				w.WriteHeader(http.StatusBadRequest)
			}
		default:
			t.Errorf("unexpected path: %s", r.URL.Path)
			w.WriteHeader(http.StatusNotFound)
		}
	})
	async := true
	image, err := client.OpenAI().Images().Generate(ctx, sdk.OpenAIImageRequest{
		Model: sdk.OpenAIImageModelGPTImage26Flare, Prompt: "fixture", Async: &async,
		Extra: map[string]any{"trace_id": originalTrace},
	})
	if err != nil || image["task_id"] != imageTaskID {
		t.Fatalf("image = %v, error = %v", image, err)
	}
	for _, req := range []sdk.OpenAITaskRetrieveRequest{{ID: image["task_id"].(string)}, {TraceID: originalTrace}} {
		result, err := client.OpenAI().Tasks().Retrieve(ctx, req)
		if err != nil || result["id"] != imageTaskID || result["trace_id"] != originalTrace || result["finished_at"] != float64(1720000001) {
			t.Fatalf("Retrieve = %v, error = %v", result, err)
		}
	}
	original, err := client.Tasks().Get(ctx, "openai", image["task_id"].(string))
	if err != nil || original["id"] != imageTaskID {
		t.Fatalf("Tasks().Get = %v, error = %v", original, err)
	}
	offset, limit := 0, 2
	min, max := 0.0, 1720000000.5
	batch, err := client.OpenAI().Tasks().RetrieveBatch(ctx, sdk.OpenAITaskBatchRequest{
		IDs: []string{imageTaskID}, TraceIDs: []string{originalTrace}, ApplicationID: "application-fixture",
		UserID: "user-fixture", Type: "images_generations", Offset: &offset, Limit: &limit,
		CreatedAtMin: &min, CreatedAtMax: &max, CountMode: "exact",
	})
	if err != nil || batch["count"] != float64(1) || batch["count_is_exact"] != true || batch["has_more"] != false {
		t.Fatalf("RetrieveBatch = %v, error = %v", batch, err)
	}
}

func TestFishModelReadsPublicContract(t *testing.T) {
	filters := url.Values{
		"page_size": {"7"}, "page_number": {"2"}, "title": {"voice & test"}, "tag": {"audio"},
		"self": {"false"}, "author_id": {"author-fixture"}, "language": {"en"},
		"title_language": {"zh"}, "sort_by": {"created_at"},
	}
	client := publicContractClient(t, func(w http.ResponseWriter, r *http.Request) {
		if r.Method != http.MethodGet || r.ContentLength != 0 {
			t.Errorf("request = %s with content length %d", r.Method, r.ContentLength)
		}
		switch r.URL.EscapedPath() {
		case "/fish/model":
			query := r.URL.Query()
			if len(query) > 0 && !reflect.DeepEqual(query, filters) {
				t.Errorf("query = %v, want %v", query, filters)
			}
			if len(query) == 0 {
				_, _ = w.Write([]byte(`{"items":[],"total":0,"has_more":false}`))
				return
			}
			_, _ = w.Write([]byte(`{"items":[{"_id":"model/fixture?#"}],"total":1,"has_more":false}`))
		case "/fish/model/model%2Ffixture%3F%23":
			if r.URL.RawQuery != "" {
				t.Errorf("unexpected query: %s", r.URL.RawQuery)
			}
			_, _ = w.Write([]byte(`{"_id":"model/fixture?#","title":"Voice fixture"}`))
		default:
			t.Errorf("unexpected path: %s", r.URL.EscapedPath())
			w.WriteHeader(http.StatusNotFound)
		}
	})
	ctx := context.Background()
	pageSize, pageNumber, selfOnly := 7, 2, false
	models, err := client.Audio().ListFishModels(ctx, sdk.FishModelListOptions{
		PageSize: &pageSize, PageNumber: &pageNumber, Title: "voice & test", Tag: "audio", SelfOnly: &selfOnly,
		AuthorID: "author-fixture", Language: "en", TitleLanguage: "zh", SortBy: "created_at",
	})
	if err != nil || models["total"] != float64(1) {
		t.Fatalf("ListFishModels = %v, error = %v", models, err)
	}
	defaults, err := client.Audio().ListFishModels(ctx, sdk.FishModelListOptions{})
	if err != nil || defaults["total"] != float64(0) {
		t.Fatalf("ListFishModels defaults = %v, error = %v", defaults, err)
	}
	modelID := models["items"].([]any)[0].(map[string]any)["_id"].(string)
	model, err := client.Audio().GetFishModel(ctx, modelID)
	if err != nil || model["_id"] != modelID || model["title"] != "Voice fixture" {
		t.Fatalf("GetFishModel = %v, error = %v", model, err)
	}
}
