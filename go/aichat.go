package acedatacloud

import "context"

// AiChatAction selects an operation on the AI Chat conversation endpoint.
type AiChatAction string

const (
	AiChatActionChat          AiChatAction = "chat"
	AiChatActionRetrieve      AiChatAction = "retrieve"
	AiChatActionRetrieveBatch AiChatAction = "retrieve_batch"
	AiChatActionUpdate        AiChatAction = "update"
	AiChatActionDelete        AiChatAction = "delete"
)

// AiChatRequest contains the parameters accepted by /aichat/conversations.
// An omitted action defaults to chat. For list fields, a pointer to an empty
// slice sends an explicit empty array.
type AiChatRequest struct {
	Action        AiChatAction      `json:"action,omitempty"`
	ID            string            `json:"id,omitempty"`
	Model         string            `json:"model,omitempty"`
	Question      string            `json:"question,omitempty"`
	Preset        *string           `json:"preset,omitempty"`
	Stateful      *bool             `json:"stateful,omitempty"`
	References    *[]string         `json:"references,omitempty"`
	IDs           *[]string         `json:"ids,omitempty"`
	Title         *string           `json:"title,omitempty"`
	Messages      *[]map[string]any `json:"messages,omitempty"`
	UserID        string            `json:"user_id,omitempty"`
	ApplicationID string            `json:"application_id,omitempty"`
}

// AiChat exposes the production AI Chat conversation endpoint.
type AiChat struct{ t *transport }

// AiChat returns the AI Chat conversation resource.
func (c *Client) AiChat() *AiChat { return &AiChat{t: c.transport} }

// Create sends a conversation action to /aichat/conversations and returns the
// response for that action.
func (a *AiChat) Create(ctx context.Context, req AiChatRequest) (map[string]any, error) {
	if message := req.validationMessage(); message != "" {
		return nil, &ValidationError{&APIError{Message: message, ErrCode: "bad_request"}}
	}
	return a.t.do(ctx, requestOpts{Method: "POST", Path: "/aichat/conversations", Body: req})
}

func (r AiChatRequest) validationMessage() string {
	switch r.Action {
	case "", AiChatActionChat:
		if r.Model == "" || r.Question == "" {
			return "chat requires model and question"
		}
	case AiChatActionRetrieve, AiChatActionUpdate, AiChatActionDelete:
		if r.ID == "" {
			return string(r.Action) + " requires id"
		}
	case AiChatActionRetrieveBatch:
		if r.IDs == nil && r.UserID == "" && r.ApplicationID == "" {
			return "retrieve_batch requires ids, user_id or application_id"
		}
	default:
		return "unsupported conversation action: " + string(r.Action)
	}
	return ""
}
