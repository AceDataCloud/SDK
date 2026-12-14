package acedatacloud

import "context"

// VeoAction is the operation sent to /veo/videos.
type VeoAction string

const (
	VeoActionTextToVideo        VeoAction = "text2video"
	VeoActionImageToVideo       VeoAction = "image2video"
	VeoActionIngredientsToVideo VeoAction = "ingredients2video"
	VeoActionGet1080p           VeoAction = "get1080p"
)

// VeoModel is a public Veo model identifier.
type VeoModel string

const (
	VeoModel31Lite            VeoModel = "veo31-lite"
	VeoModel3                 VeoModel = "veo3"
	VeoModel3Fast             VeoModel = "veo3-fast"
	VeoModel31                VeoModel = "veo31"
	VeoModel31Fast            VeoModel = "veo31-fast"
	VeoModel31FastIngredients VeoModel = "veo31-fast-ingredients"
)

// VeoResolution is an optional generation resolution; the server defaults to 720p.
type VeoResolution string

const (
	VeoResolution720p  VeoResolution = "720p"
	VeoResolution1080p VeoResolution = "1080p"
)

// VeoAspectRatio is an optional output orientation.
type VeoAspectRatio string

const (
	VeoAspectRatioLandscape VeoAspectRatio = "16:9"
	VeoAspectRatioPortrait  VeoAspectRatio = "9:16"
)

// VeoGenerateRequest holds the inputs supported by the public Veo video endpoint.
// Select the operation with Action. Supply VideoID for get1080p or ImageURLs
// for image and ingredient generation. Async defaults to true.
type VeoGenerateRequest struct {
	Action      VeoAction      `json:"action"`
	Model       VeoModel       `json:"model,omitempty"`
	Resolution  VeoResolution  `json:"resolution,omitempty"`
	Prompt      string         `json:"prompt,omitempty"`
	VideoID     string         `json:"video_id,omitempty"`
	Translation *bool          `json:"translation,omitempty"`
	AspectRatio VeoAspectRatio `json:"aspect_ratio,omitempty"`
	ImageURLs   []string       `json:"image_urls,omitempty"`
	CallbackURL string         `json:"callback_url,omitempty"`
	Async       *bool          `json:"async,omitempty"`
}

// Veo exposes the Veo video endpoint and creates handles for its task endpoint.
type Veo struct{ t *transport }

// Veo returns the provider-specific Veo client.
func (c *Client) Veo() *Veo { return &Veo{t: c.transport} }

// Generate submits an operation and returns a handle for the resulting task.
// The handle is already complete when the response contains the video.
func (v *Veo) Generate(ctx context.Context, req VeoGenerateRequest) (*TaskHandle, error) {
	if req.Action == "" {
		return nil, &ValidationError{&APIError{Message: "Veo action is required", ErrCode: "bad_request"}}
	}
	if req.Async == nil {
		async := true
		req.Async = &async
	}
	result, err := v.t.do(ctx, requestOpts{Method: "POST", Path: "/veo/videos", Body: req})
	if err != nil {
		return nil, err
	}
	return newTaskHandle(taskIDFrom(result), endpointFor("veo"), v.t, result), nil
}
