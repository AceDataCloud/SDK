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
	// Model identifier. Use magi-2.
	Model string
	// Describe the subject, action, camera movement and sound in up to 15,000 characters. Required for text-only gen
	Prompt string
	// Public HTTPS image URL for the opening frame. Choose frames or reference media for a request.
	FirstFrameURL string
	// Public HTTPS image URL for the closing frame. Requires first_frame_url.
	LastFrameURL string
	// Public HTTPS URLs for up to 10 reference images. Describe how to use them in the prompt.
	ImageURLs []string
	// Public HTTPS URLs for up to 5 reference videos. May be combined with reference images and audio.
	VideoURLs []string
	// Public HTTPS URLs for up to 5 reference audio clips.
	AudioURLs []string
	// Requested clip length in whole seconds, from 4 to 30. Defaults to 5.
	Duration int
	// Output aspect ratio. Defaults to 16:9. Use adaptive to let the model choose.
	Ratio string
	// Output resolution. The supported value is 1080p.
	Resolution string
	// Generate an audio track. Defaults to true. Use false for silent video.
	GenerateAudio *bool
	// Optional switch for prompt enhancement.
	EnhancePrompt *bool
	// Optional random seed, from -1 to 4294967295.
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
	// Use retrieve for a single task. This is the default action.
	Action string
	// Task ID from generation. Provide either id or trace_id.
	ID string
	// Submission trace ID. Query it from the original account and application.
	TraceID string
	// Between 1 and 100 task IDs, in the desired result order. Use either ids or trace_ids.
	IDs []string
	// Between 1 and 100 trace IDs. Use the original account and application.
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
