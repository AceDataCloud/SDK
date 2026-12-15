// Code generated from the platform OpenAPI spec. DO NOT EDIT.
// Regenerate with: python scripts/generate_providers.py

package acedatacloud

import "context"

// Acemusic is the acemusic provider client.
type Acemusic struct {
	t *transport
}

// AcemusicGenerateRequest is the input to acemusic.Generate.
type AcemusicGenerateRequest struct {
	// generate creates new songs, upload imports one MP3 audio reference, cover reworks one owned track, and mashup
	Action string
	// Generation supports both models. Cover and mashup use acemusic-v1.1. Omit for upload.
	Model string
	// Only used by generate: false for an idea, true for supplied lyrics.
	Custom bool
	// Creation idea. Required when custom is false.
	Prompt string
	// Lyrics for custom generation, cover or mashup.
	Lyric string
	// Musical style for custom generation, cover or mashup.
	Style string
	// Required for custom generation; optional for cover and mashup.
	Title string
	// Publicly downloadable HTTPS MP3 URL. Keep the link reachable until the task delivers the playback and download
	AudioURL string
	// Optional display name for an upload.
	Name string
	// Public platform track ID owned by the caller. Required for cover; optional on upload to associate the import w
	AudioID string
	// Two or three distinct, compatible, caller-owned platform track IDs.
	MashupAudioIDs []string
	// Audio reference strength for cover and mashup. Defaults to 60.
	AudioInfluence float64
	// Style influence for acemusic-v1.1 custom generation, cover and mashup. Defaults to 80 when omitted.
	StyleInfluence int
	// The platform asset ID from a successful import owned by this caller.
	AssetID string
	// Reference asset type. It must match the imported asset.
	AssetType string
	// optional
	IdempotencyKey string
	// Async submits without blocking; poll the returned handle. Defaults true.
	Async *bool
	// CallbackURL optionally receives the completion webhook.
	CallbackURL string
	// Extra fields merged into the request body.
	Extra map[string]any
}

func (r AcemusicGenerateRequest) toBody() map[string]any {
	body := map[string]any{}
	if r.Action != "" {
		body["action"] = r.Action
	} else {
		body["action"] = "generate"
	}
	if r.Model != "" {
		body["model"] = r.Model
	}
	if r.Custom {
		body["custom"] = r.Custom
	}
	if r.Prompt != "" {
		body["prompt"] = r.Prompt
	}
	if r.Lyric != "" {
		body["lyric"] = r.Lyric
	}
	if r.Style != "" {
		body["style"] = r.Style
	}
	if r.Title != "" {
		body["title"] = r.Title
	}
	if r.AudioURL != "" {
		body["audio_url"] = r.AudioURL
	}
	if r.Name != "" {
		body["name"] = r.Name
	}
	if r.AudioID != "" {
		body["audio_id"] = r.AudioID
	}
	if r.MashupAudioIDs != nil {
		body["mashup_audio_ids"] = r.MashupAudioIDs
	}
	if r.AudioInfluence != 0 {
		body["audio_influence"] = r.AudioInfluence
	}
	if r.StyleInfluence != 0 {
		body["style_influence"] = r.StyleInfluence
	}
	if r.AssetID != "" {
		body["asset_id"] = r.AssetID
	}
	if r.AssetType != "" {
		body["asset_type"] = r.AssetType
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

// Generate ACE Music Audios
func (c *Acemusic) Generate(ctx context.Context, req AcemusicGenerateRequest) (*TaskHandle, error) {
	result, err := c.t.do(ctx, requestOpts{
		Method: "POST",
		Path:   "/acemusic/audios",
		Body:   req.toBody(),
		ExtraHeaders: func() map[string]string {
			headers := map[string]string{}
			if req.IdempotencyKey != "" {
				headers["Idempotency-Key"] = req.IdempotencyKey
			}
			return headers
		}(),
	})
	if err != nil {
		return nil, err
	}
	return newTaskHandle(taskIDFrom(result), "/acemusic/tasks", c.t, result), nil
}

// AcemusicUploadAssetRequest is the input to acemusic.UploadAsset.
type AcemusicUploadAssetRequest struct {
	// Reference type. Imports accept standard MIDI, PNG/JPEG/WebP images, or MP4 video up to 60 seconds. Each type i
	Type string
	// A publicly downloadable HTTPS source URL. Local files can first be uploaded to the platform file service.
	URL string
	// Optional asset display name.
	Name string
	// optional
	IdempotencyKey string
	// Async submits without blocking; poll the returned handle. Defaults true.
	Async *bool
	// CallbackURL optionally receives the completion webhook.
	CallbackURL string
	// Extra fields merged into the request body.
	Extra map[string]any
}

func (r AcemusicUploadAssetRequest) toBody() map[string]any {
	body := map[string]any{}
	body["type"] = r.Type
	body["url"] = r.URL
	if r.Name != "" {
		body["name"] = r.Name
	}
	body["async"] = true
	if r.Async != nil {
		body["async"] = *r.Async
	}
	body["action"] = "upload"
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

// UploadAsset Import one MIDI, image or video asset as a priced task where enabled.
func (c *Acemusic) UploadAsset(ctx context.Context, req AcemusicUploadAssetRequest) (*TaskHandle, error) {
	result, err := c.t.do(ctx, requestOpts{
		Method: "POST",
		Path:   "/acemusic/assets",
		Body:   req.toBody(),
		ExtraHeaders: func() map[string]string {
			headers := map[string]string{}
			if req.IdempotencyKey != "" {
				headers["Idempotency-Key"] = req.IdempotencyKey
			}
			return headers
		}(),
	})
	if err != nil {
		return nil, err
	}
	return newTaskHandle(taskIDFrom(result), "/acemusic/tasks", c.t, result), nil
}

// AcemusicGetAssetRequest is the input to acemusic.GetAsset.
type AcemusicGetAssetRequest struct {
	// The platform asset ID from a successful import owned by this caller.
	ID string
	// Extra fields merged into the request body.
	Extra map[string]any
}

func (r AcemusicGetAssetRequest) toBody() map[string]any {
	body := map[string]any{}
	body["id"] = r.ID
	body["action"] = "retrieve"
	for k, v := range r.Extra {
		if _, exists := body[k]; !exists {
			body[k] = v
		}
	}
	return body
}

// GetAsset Read one owned reference asset by its platform asset ID for free.
func (c *Acemusic) GetAsset(ctx context.Context, req AcemusicGetAssetRequest) (*AcemusicAssetResult, error) {
	return decodeAcemusicAssetResponse[AcemusicAssetResult](c.t.do(ctx, requestOpts{
		Method: "POST",
		Path:   "/acemusic/assets",
		Body:   req.toBody(),
	}))
}

// AcemusicListAssetsRequest is the input to acemusic.ListAssets.
type AcemusicListAssetsRequest struct {
	// Reference type. Imports accept standard MIDI, PNG/JPEG/WebP images, or MP4 video up to 60 seconds. Each type i
	Type string
	// optional
	Page int
	// optional
	PageSize int
	// Extra fields merged into the request body.
	Extra map[string]any
}

func (r AcemusicListAssetsRequest) toBody() map[string]any {
	body := map[string]any{}
	if r.Type != "" {
		body["type"] = r.Type
	}
	if r.Page != 0 {
		body["page"] = r.Page
	}
	if r.PageSize != 0 {
		body["page_size"] = r.PageSize
	}
	body["action"] = "retrieve"
	for k, v := range r.Extra {
		if _, exists := body[k]; !exists {
			body[k] = v
		}
	}
	return body
}

// ListAssets List owned reference assets with optional type filtering for free.
func (c *Acemusic) ListAssets(ctx context.Context, req AcemusicListAssetsRequest) (*AcemusicAssetList, error) {
	return decodeAcemusicAssetResponse[AcemusicAssetList](c.t.do(ctx, requestOpts{
		Method: "POST",
		Path:   "/acemusic/assets",
		Body:   req.toBody(),
	}))
}

// AcemusicLyricsRequest is the input to acemusic.Lyrics.
type AcemusicLyricsRequest struct {
	// required
	Prompt string
	// optional
	Style string
	// CallbackURL optionally receives the completion webhook.
	CallbackURL string
	// Extra fields merged into the request body.
	Extra map[string]any
}

func (r AcemusicLyricsRequest) toBody() map[string]any {
	body := map[string]any{}
	body["prompt"] = r.Prompt
	if r.Style != "" {
		body["style"] = r.Style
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

// Lyrics ACE Music Lyrics
func (c *Acemusic) Lyrics(ctx context.Context, req AcemusicLyricsRequest) (map[string]any, error) {
	return c.t.do(ctx, requestOpts{
		Method: "POST",
		Path:   "/acemusic/lyrics",
		Body:   req.toBody(),
	})
}

// AcemusicTasksRequest is the input to acemusic.Tasks.
type AcemusicTasksRequest struct {
	// required
	Action string
	// optional
	ID string
	// optional
	IDs []string
	// optional
	Page int
	// optional
	PageSize int
	// Optional history type filter.
	Type string
	// Alternative history page size; use page/page_size or limit/offset consistently.
	Limit int
	// optional
	Offset int
	// Inclusive creation-time lower bound, Unix seconds.
	CreatedAtMin float64
	// Inclusive creation-time upper bound, Unix seconds.
	CreatedAtMax float64
	// CallbackURL optionally receives the completion webhook.
	CallbackURL string
	// Extra fields merged into the request body.
	Extra map[string]any
}

func (r AcemusicTasksRequest) toBody() map[string]any {
	body := map[string]any{}
	body["action"] = r.Action
	if r.ID != "" {
		body["id"] = r.ID
	}
	if r.IDs != nil {
		body["ids"] = r.IDs
	}
	if r.Page != 0 {
		body["page"] = r.Page
	}
	if r.PageSize != 0 {
		body["page_size"] = r.PageSize
	}
	if r.Type != "" {
		body["type"] = r.Type
	}
	if r.Limit != 0 {
		body["limit"] = r.Limit
	}
	if r.Offset != 0 {
		body["offset"] = r.Offset
	}
	if r.CreatedAtMin != 0 {
		body["created_at_min"] = r.CreatedAtMin
	}
	if r.CreatedAtMax != 0 {
		body["created_at_max"] = r.CreatedAtMax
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

// Tasks ACE Music Tasks
func (c *Acemusic) Tasks(ctx context.Context, req AcemusicTasksRequest) (map[string]any, error) {
	return c.t.do(ctx, requestOpts{
		Method: "POST",
		Path:   "/acemusic/tasks",
		Body:   req.toBody(),
	})
}
