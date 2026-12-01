package acedatacloud

import (
	"context"
	"encoding/json"
)

const aiChatV2Path = "/aichat2/conversations"

// AiChatV2Action selects an operation on the Alpha conversation endpoint.
type AiChatV2Action string

const (
	AiChatV2ActionChat          AiChatV2Action = "chat"
	AiChatV2ActionRetrieve      AiChatV2Action = "retrieve"
	AiChatV2ActionRetrieveBatch AiChatV2Action = "retrieve_batch"
	AiChatV2ActionUpdate        AiChatV2Action = "update"
	AiChatV2ActionDelete        AiChatV2Action = "delete"
	AiChatV2ActionShare         AiChatV2Action = "share"
	AiChatV2ActionUnshare       AiChatV2Action = "unshare"
)

// AiChatV2Message accepts AiChatV2Text or AiChatV2Parts.
type AiChatV2Message interface{ aiChatV2Message() }

// AiChatV2Text contains a single text message.
type AiChatV2Text string

func (AiChatV2Text) aiChatV2Message() {}

// AiChatV2Parts contains the text and attachment parts of a message.
type AiChatV2Parts []AiChatV2MessagePart

func (AiChatV2Parts) aiChatV2Message() {}

// AiChatV2MessagePart represents a text, image_url, or file_url message part.
type AiChatV2MessagePart struct {
	Type     string              `json:"type"`
	Text     string              `json:"text,omitempty"`
	ImageURL *AiChatV2Attachment `json:"image_url,omitempty"`
	FileURL  *AiChatV2Attachment `json:"file_url,omitempty"`
}

// AiChatV2Attachment references an image or file by URL.
type AiChatV2Attachment struct {
	URL string `json:"url"`
}

// AiChatV2ToolResult returns the output of a previously requested tool call.
type AiChatV2ToolResult struct {
	ToolUseID string `json:"tool_use_id"`
	Output    string `json:"output"`
	IsError   *bool  `json:"is_error,omitempty"`
}

// AiChatV2Request contains the parameters accepted by /aichat2/conversations.
type AiChatV2Request struct {
	Action            AiChatV2Action        `json:"action,omitempty"`
	ID                string                `json:"id,omitempty"`
	Model             string                `json:"model,omitempty"`
	Question          string                `json:"question,omitempty"`
	Message           AiChatV2Message       `json:"message,omitempty"`
	Stateful          *bool                 `json:"stateful,omitempty"`
	References        *[]string             `json:"references,omitempty"`
	Preset            *string               `json:"preset,omitempty"`
	MaxTurns          *int                  `json:"max_turns,omitempty"`
	Async             *bool                 `json:"async,omitempty"`
	CallbackURL       string                `json:"callback_url,omitempty"`
	AllowedSkills     *[]string             `json:"allowed_skills,omitempty"`
	AllowedMCPServers *[]string             `json:"allowed_mcp_servers,omitempty"`
	UnattendedPolicy  *map[string]any       `json:"unattended_policy,omitempty"`
	ToolResults       *[]AiChatV2ToolResult `json:"tool_results,omitempty"`
	Messages          *[]map[string]any     `json:"messages,omitempty"`
	Title             *string               `json:"title,omitempty"`
	UserID            string                `json:"user_id,omitempty"`
	ApplicationID     string                `json:"application_id,omitempty"`
	ModelGroup        string                `json:"model_group,omitempty"`
	Offset            *int                  `json:"offset,omitempty"`
	Limit             *int                  `json:"limit,omitempty"`
}

// AiChatV2 exposes the Alpha conversation endpoint.
type AiChatV2 struct{ t *transport }

// AiChatV2 returns the Alpha conversation resource.
func (c *Client) AiChatV2() *AiChatV2 { return &AiChatV2{t: c.transport} }

// Create sends a JSON conversation action. Use retrieve with the returned ID
// after async chat.
func (a *AiChatV2) Create(ctx context.Context, req AiChatV2Request) (map[string]any, error) {
	return a.t.do(ctx, requestOpts{Method: "POST", Path: aiChatV2Path, Body: req})
}

// CreateStream yields structured SSE conversation events until completion or
// context cancellation. Read the error channel for request or decoding errors.
func (a *AiChatV2) CreateStream(ctx context.Context, req AiChatV2Request) (<-chan map[string]any, <-chan error) {
	ctx, cancel := context.WithCancel(ctx)
	raw, transportErrors := a.t.stream(ctx, aiChatV2Path, req)
	events := make(chan map[string]any)
	errors := make(chan error, 1)
	go func() {
		defer close(events)
		defer close(errors)
		defer cancel()
		for data := range raw {
			var event map[string]any
			if err := json.Unmarshal(data, &event); err != nil {
				errors <- err
				return
			}
			select {
			case events <- event:
			case <-ctx.Done():
				errors <- ctx.Err()
				return
			}
		}
		if err := <-transportErrors; err != nil {
			errors <- err
		} else if err := ctx.Err(); err != nil {
			errors <- err
		}
	}()
	return events, errors
}
