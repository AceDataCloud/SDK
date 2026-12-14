// Code generated from the platform OpenAPI spec. DO NOT EDIT.
// Regenerate with: python scripts/generate_providers.py

package acedatacloud

import "context"

// Magi is the magi provider client.
type Magi struct {
	t *transport
}

// MagiGenerateRequest is the input to magi.Generate.
type MagiGenerateRequest struct {
	// optional
	Model string
	// optional
	Prompt string
	// optional
	FirstFrameURL string
	// optional
	LastFrameURL string
	// optional
	ImageURLs []string
	// optional
	VideoURLs []string
	// optional
	AudioURLs []string
	// optional
	Duration int
	// optional
	Ratio string
	// optional
	Resolution string
	// optional
	GenerateAudio *bool
	// optional
	EnhancePrompt *bool
	// optional
	Seed *int
	// Async submits without blocking; poll the returned handle. Defaults true.
	Async *bool
	// CallbackURL optionally receives the completion webhook.
	CallbackURL string
	// Extra fields merged into the request body.
	Extra map[string]any
}

func (r MagiGenerateRequest) toBody() map[string]any {
	body := map[string]any{}
	if r.Model != "" {
		body["model"] = r.Model
	} else {
		body["model"] = "magi-2"
	}
	if r.Prompt != "" {
		body["prompt"] = r.Prompt
	}
	if r.FirstFrameURL != "" {
		body["first_frame_url"] = r.FirstFrameURL
	}
	if r.LastFrameURL != "" {
		body["last_frame_url"] = r.LastFrameURL
	}
	if r.ImageURLs != nil {
		body["image_urls"] = r.ImageURLs
	}
	if r.VideoURLs != nil {
		body["video_urls"] = r.VideoURLs
	}
	if r.AudioURLs != nil {
		body["audio_urls"] = r.AudioURLs
	}
	if r.Duration != 0 {
		body["duration"] = r.Duration
	} else {
		body["duration"] = 5
	}
	if r.Ratio != "" {
		body["ratio"] = r.Ratio
	} else {
		body["ratio"] = "16:9"
	}
	if r.Resolution != "" {
		body["resolution"] = r.Resolution
	} else {
		body["resolution"] = "1080p"
	}
	if r.GenerateAudio != nil {
		body["generate_audio"] = *r.GenerateAudio
	}
	if r.EnhancePrompt != nil {
		body["enhance_prompt"] = *r.EnhancePrompt
	}
	if r.Seed != nil {
		body["seed"] = *r.Seed
	}
	body["async"] = true
	if r.Async != nil {
		body["async"] = *r.Async
	}
	if r.CallbackURL != "" {
		body["callback_url"] = r.CallbackURL
	}
	for k, v := range r.Extra {
		if _, exists := body[k]; !exists {
			body[k] = v
		}
	}
	return body
}

// Generate Generate a MAGI video
func (c *Magi) Generate(ctx context.Context, req MagiGenerateRequest) (*TaskHandle, error) {
	result, err := c.t.do(ctx, requestOpts{
		Method: "POST",
		Path:   "/magi/videos",
		Body:   req.toBody(),
	})
	if err != nil {
		return nil, err
	}
	return newTaskHandle(taskIDFrom(result), "/magi/tasks", c.t, result), nil
}

// MagiTasksRequest is the input to magi.Tasks.
type MagiTasksRequest struct {
	// optional
	Action string
	// optional
	ID string
	// optional
	TraceID string
	// optional
	IDs []string
	// optional
	TraceIDs []string
	// Extra fields merged into the request body.
	Extra map[string]any
}

func (r MagiTasksRequest) toBody() map[string]any {
	body := map[string]any{}
	if r.Action != "" {
		body["action"] = r.Action
	} else {
		body["action"] = "retrieve"
	}
	if r.ID != "" {
		body["id"] = r.ID
	}
	if r.TraceID != "" {
		body["trace_id"] = r.TraceID
	}
	if r.IDs != nil {
		body["ids"] = r.IDs
	}
	if r.TraceIDs != nil {
		body["trace_ids"] = r.TraceIDs
	}
	for k, v := range r.Extra {
		if _, exists := body[k]; !exists {
			body[k] = v
		}
	}
	return body
}

// Tasks Retrieve a MAGI video task
func (c *Magi) Tasks(ctx context.Context, req MagiTasksRequest) (map[string]any, error) {
	return c.t.do(ctx, requestOpts{
		Method: "POST",
		Path:   "/magi/tasks",
		Body:   req.toBody(),
	})
}
