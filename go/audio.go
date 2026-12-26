package acedatacloud

import (
	"context"
	"net/url"
	"strconv"
)

// AudioGenerateRequest is the input to audio.generate.
type AudioGenerateRequest struct {
	// Prompt is the required text prompt (or text-to-speech text for fish).
	Prompt string
	// Provider selects the backend: "suno", "producer", "fish", "acemusic".
	Provider string
	// Model is optional — provider-specific model identifier.
	Model string
	// Tags is optional style tags (suno/producer).
	Tags string
	// CallbackURL optionally receives the task completion webhook.
	CallbackURL string
	// Async, when true, returns a task_id without requiring a CallbackURL.
	Async bool
	// Extra fields merged into the request body.
	Extra map[string]any
}

// AudioResource groups audio/music generation endpoints.
type AudioResource struct{ t *transport }

// FishModelListOptions contains the filters and pagination for Fish voice models.
type FishModelListOptions struct {
	PageSize   *int
	PageNumber *int
	Title      string
	Tag        string
	// SelfOnly filters for voices created by this account on Ace Data Cloud.
	SelfOnly      *bool
	AuthorID      string
	Language      string
	TitleLanguage string
	SortBy        string
}

// ListFishModels returns Fish voice models matching the supplied filters.
func (a *AudioResource) ListFishModels(ctx context.Context, opts FishModelListOptions) (map[string]any, error) {
	query := url.Values{}
	for key, value := range map[string]string{
		"title": opts.Title, "tag": opts.Tag, "author_id": opts.AuthorID,
		"language": opts.Language, "title_language": opts.TitleLanguage, "sort_by": opts.SortBy,
	} {
		if value != "" {
			query.Set(key, value)
		}
	}
	if opts.PageSize != nil {
		query.Set("page_size", strconv.Itoa(*opts.PageSize))
	}
	if opts.PageNumber != nil {
		query.Set("page_number", strconv.Itoa(*opts.PageNumber))
	}
	if opts.SelfOnly != nil {
		query.Set("self", strconv.FormatBool(*opts.SelfOnly))
	}
	return a.t.do(ctx, requestOpts{Method: "GET", Path: "/fish/model", Query: query})
}

// GetFishModel returns the Fish voice model with the supplied ID.
func (a *AudioResource) GetFishModel(ctx context.Context, id string) (map[string]any, error) {
	if id == "" {
		return nil, &ValidationError{&APIError{Message: "Fish model ID is required", ErrCode: "bad_request"}}
	}
	return a.t.do(ctx, requestOpts{Method: "GET", Path: "/fish/model/" + url.PathEscape(id)})
}

// Generate enqueues an audio task. It returns a TaskHandle for polling
// when the server responds asynchronously, or the direct result map when
// the server produced the audio synchronously.
func (a *AudioResource) Generate(ctx context.Context, req AudioGenerateRequest) (*TaskHandle, map[string]any, error) {
	provider := req.Provider
	if provider == "" {
		provider = "suno"
	}
	var (
		body     map[string]any
		endpoint string
		headers  map[string]string
	)
	if provider == "fish" {
		body = map[string]any{"text": req.Prompt}
		endpoint = "/fish/tts"
		// Fish selects the voice model via a header, not the body.
		if req.Model != "" {
			headers = map[string]string{"model": req.Model}
		}
	} else {
		body = map[string]any{"prompt": req.Prompt}
		if req.Tags != "" {
			if provider == "acemusic" {
				body["style"] = req.Tags
			} else {
				body["tags"] = req.Tags
			}
		}
		if req.Model != "" {
			body["model"] = req.Model
		}
		endpoint = "/" + provider + "/audios"
	}
	if req.CallbackURL != "" {
		body["callback_url"] = req.CallbackURL
	}
	if req.Async {
		body["async"] = true
	}
	for k, v := range req.Extra {
		if _, exists := body[k]; !exists {
			body[k] = v
		}
	}
	result, err := a.t.do(ctx, requestOpts{Method: "POST", Path: endpoint, Body: body, ExtraHeaders: headers})
	if err != nil {
		return nil, nil, err
	}
	taskID, _ := result["task_id"].(string)
	if taskID == "" {
		return nil, result, nil
	}
	var submitted map[string]any
	if result["status"] == "submission_unknown" {
		submitted = result
	}
	handle := newTaskHandle(taskID, endpointFor(provider), a.t, submitted)
	return handle, result, nil
}
