package acedatacloud_test

import (
	"context"
	"encoding/json"
	"errors"
	"io"
	"net/http"
	"net/http/httptest"
	"reflect"
	"sync/atomic"
	"testing"

	acedatacloud "github.com/AceDataCloud/SDK/go"
)

func TestAiChatConversationActions(t *testing.T) {
	const conversationID = "conversation-original"
	stateful := false
	emptyTitle := ""
	ids := []string{conversationID}
	messages := []map[string]any{}
	references := []string{"fixture reference"}
	tests := []struct {
		name string
		req  acedatacloud.AiChatRequest
		body string
	}{
		{"default chat", acedatacloud.AiChatRequest{Model: "gpt-4.1", Question: "fixture", Stateful: &stateful, References: &references},
			`{"model":"gpt-4.1","question":"fixture","stateful":false,"references":["fixture reference"]}`},
		{"follow-up chat", acedatacloud.AiChatRequest{Action: acedatacloud.AiChatActionChat, ID: conversationID, Model: "gpt-4.1", Question: "follow up"},
			`{"action":"chat","id":"conversation-original","model":"gpt-4.1","question":"follow up"}`},
		{"retrieve", acedatacloud.AiChatRequest{Action: acedatacloud.AiChatActionRetrieve, ID: conversationID},
			`{"action":"retrieve","id":"conversation-original"}`},
		{"retrieve explicit IDs", acedatacloud.AiChatRequest{Action: acedatacloud.AiChatActionRetrieveBatch, IDs: &ids},
			`{"action":"retrieve_batch","ids":["conversation-original"]}`},
		{"retrieve by user", acedatacloud.AiChatRequest{Action: acedatacloud.AiChatActionRetrieveBatch, UserID: "fixture-user"},
			`{"action":"retrieve_batch","user_id":"fixture-user"}`},
		{"retrieve by application", acedatacloud.AiChatRequest{Action: acedatacloud.AiChatActionRetrieveBatch, ApplicationID: "fixture-app"},
			`{"action":"retrieve_batch","application_id":"fixture-app"}`},
		{"update", acedatacloud.AiChatRequest{Action: acedatacloud.AiChatActionUpdate, ID: conversationID, Title: &emptyTitle, Messages: &messages},
			`{"action":"update","id":"conversation-original","title":"","messages":[]}`},
		{"delete", acedatacloud.AiChatRequest{Action: acedatacloud.AiChatActionDelete, ID: conversationID},
			`{"action":"delete","id":"conversation-original"}`},
	}
	for _, test := range tests {
		t.Run(test.name, func(t *testing.T) {
			var want map[string]any
			if err := json.Unmarshal([]byte(test.body), &want); err != nil {
				t.Fatal(err)
			}
			server := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
				if r.Method != http.MethodPost || r.URL.Path != "/aichat/conversations" || r.Header.Get("Authorization") != "Bearer fixture-token" {
					t.Errorf("unexpected request: %s %s", r.Method, r.URL.Path)
				}
				var actual map[string]any
				if err := json.NewDecoder(r.Body).Decode(&actual); err != nil {
					t.Errorf("decode request: %v", err)
				}
				if !reflect.DeepEqual(actual, want) {
					t.Errorf("request body = %#v, want %#v", actual, want)
				}
				w.Header().Set("Content-Type", "application/json")
				_, _ = io.WriteString(w, `{"id":"conversation-original","answer":"fixture"}`)
			}))
			defer server.Close()
			client, err := acedatacloud.NewClient(acedatacloud.WithAPIToken("fixture-token"), acedatacloud.WithBaseURL(server.URL))
			if err != nil {
				t.Fatal(err)
			}
			result, err := client.AiChat().Create(context.Background(), test.req)
			if err != nil || result["id"] != conversationID || result["answer"] != "fixture" {
				t.Fatalf("result = %#v, err = %v", result, err)
			}
		})
	}
}

func TestAiChatInvalidRequestNeverMakesHTTPCall(t *testing.T) {
	var requests atomic.Int32
	server := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		requests.Add(1)
		w.WriteHeader(http.StatusBadRequest)
	}))
	defer server.Close()
	client, err := acedatacloud.NewClient(acedatacloud.WithAPIToken("fixture-token"), acedatacloud.WithBaseURL(server.URL))
	if err != nil {
		t.Fatal(err)
	}
	for _, req := range []acedatacloud.AiChatRequest{
		{Model: "gpt-4.1"},
		{Action: acedatacloud.AiChatActionRetrieve},
		{Action: acedatacloud.AiChatActionRetrieveBatch},
		{Action: acedatacloud.AiChatActionUpdate},
		{Action: acedatacloud.AiChatActionDelete},
		{Action: "unknown"},
	} {
		var validation *acedatacloud.ValidationError
		if _, err := client.AiChat().Create(context.Background(), req); !errors.As(err, &validation) {
			t.Errorf("action %q error = %v, want ValidationError", req.Action, err)
		}
	}
	if requests.Load() != 0 {
		t.Fatalf("invalid inputs made %d HTTP requests", requests.Load())
	}
}
