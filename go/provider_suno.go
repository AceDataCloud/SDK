// Code generated from the platform OpenAPI spec. DO NOT EDIT.
// Regenerate with: python scripts/generate_providers.py

package acedatacloud

import (
	"context"
	"strings"
)

// Suno is the suno provider client.
type Suno struct {
	t *transport
}

// SunoGenerateRequest is the input to suno.Generate.
type SunoGenerateRequest struct {
	// Lyrics for custom generation, up to 5000 characters. For replace_section, pass the new lyrics for the selected
	Lyric string
	// Select a V6 song model for new integrations. The API defaults to chirp-v6. Existing IDs keep their original pr
	Model string
	// Music style description, up to 1000 characters. Also accepted for add_stem.
	Style string
	// Custom song title, up to 100 characters. Optional for add_stem; required for adjust_speed.
	Title string
	// Types of operations for generating music. `generate`: Generate audio based on prompts; `extend`: Continue gene
	Action string
	// Whether to enable the custom mode flag. If `true`, the audio will be generated based on the lyrics; otherwise,
	Custom bool
	// For replace_section, use local new lyrics for the selected interval, preferably matching lyric, not inspiratio
	Prompt string
	// Audio ID used for generating additional audio based on existing audio. This field is required when `action` is
	AudioID string
	// Target length of the generated track in seconds, given as an integer, typically between 10 and 360. It is main
	Duration int
	// The "Weirdness" advanced parameter in the Suno official custom mode has a value range of 0 to 1, with higher v
	Weirdness float64
	// A list of reference audio URLs for inspiration, requiring 1 to 4 publicly accessible audio addresses. This fie
	AudioURLs []string
	// Singer style or cloned voice Persona ID for generation and cover / upload_cover. For a private voice, first up
	PersonaID string
	// Continue generating from the specified time point (seconds) of the existing audio. For example, 213.5 means to
	ContinueAt float64
	// Add the end time of the sample for the uploaded audio, which must be less than the total duration of the song.
	SamplesEnd float64
	// The weight of the uploaded reference audio, with a value range from 0 to 1, where a higher value indicates gre
	AudioWeight float64
	// Pure accompaniment mode (no lyrics), default is `false`. When set to `true`, the lyrics filled in above will b
	Instrumental bool
	// Prompts for automatically generating lyrics, effective only when `custom` is `true` and `lyric` is empty.
	LyricPrompt map[string]any
	// Vocal gender preference, 'm' or 'f'.
	VocalGender string
	// Add a default start time for the uploaded audio sample, with a default value of 0.
	SamplesStart float64
	// No fixed character limit is currently enforced; keep it concise. Styles or genres to exclude in custom mode (`
	NegativeTags string
	// The "Style Influence" advanced parameter in the Suno official custom mode has a value range of 0 to 1, with hi
	StyleInfluence float64
	// Audio ID list for mixing and mashup. This field is required when `action` is `mashup`.
	MashupAudioIDs []string
	// Add the end time of the AI voice to the uploaded audio, which must be less than the total duration of the song
	OverpaintingEnd float64
	// Add the end time for the AI accompaniment to the uploaded audio, which must be less than the total duration of
	UnderpaintingEnd float64
	// Set the default start time for the AI voice of the uploaded audio to 0.
	OverpaintingStart float64
	// Remaster-only variation intensity: subtle, normal or high. Defaults to normal.
	VariationCategory string
	// When `action` is `replace_section`, specify the end time (in seconds) of the segment to be replaced.
	ReplaceSectionEnd float64
	// Set the default start time for the AI accompaniment added to the uploaded audio, with a default value of 0.
	UnderpaintingStart float64
	// When `action` is `replace_section`, specify the start time (in seconds) of the segment to be replaced.
	ReplaceSectionStart float64
	// For replace_section, full_song (default) stitches both candidates and returns 2 complete songs without another
	ReplaceSectionResultMode string
	// Async submits without blocking; poll the returned handle. Defaults true.
	Async *bool
	// CallbackURL optionally receives the completion webhook.
	CallbackURL string
	// Extra fields merged into the request body.
	Extra map[string]any
}

func (r SunoGenerateRequest) toBody() map[string]any {
	body := map[string]any{}
	if r.Lyric != "" {
		body["lyric"] = r.Lyric
	}
	if r.Model != "" {
		body["model"] = r.Model
	}
	if r.Style != "" {
		body["style"] = r.Style
	}
	if r.Title != "" {
		body["title"] = r.Title
	}
	if r.Action != "" {
		body["action"] = r.Action
	}
	body["custom"] = r.Custom
	if r.Prompt != "" {
		body["prompt"] = r.Prompt
	}
	if r.AudioID != "" {
		body["audio_id"] = r.AudioID
	}
	if r.Duration != 0 {
		body["duration"] = r.Duration
	}
	if r.Weirdness != 0 {
		body["weirdness"] = r.Weirdness
	}
	if r.AudioURLs != nil {
		body["audio_urls"] = r.AudioURLs
	}
	if r.PersonaID != "" {
		body["persona_id"] = r.PersonaID
	}
	if r.ContinueAt != 0 {
		body["continue_at"] = r.ContinueAt
	}
	if r.SamplesEnd != 0 {
		body["samples_end"] = r.SamplesEnd
	}
	if r.AudioWeight != 0 {
		body["audio_weight"] = r.AudioWeight
	}
	body["instrumental"] = r.Instrumental
	if r.LyricPrompt != nil {
		body["lyric_prompt"] = r.LyricPrompt
	}
	if r.VocalGender != "" {
		body["vocal_gender"] = r.VocalGender
	}
	if r.SamplesStart != 0 {
		body["samples_start"] = r.SamplesStart
	}
	if r.NegativeTags != "" {
		body["negative_tags"] = r.NegativeTags
	}
	if r.StyleInfluence != 0 {
		body["style_influence"] = r.StyleInfluence
	}
	if r.MashupAudioIDs != nil {
		body["mashup_audio_ids"] = r.MashupAudioIDs
	}
	if r.OverpaintingEnd != 0 {
		body["overpainting_end"] = r.OverpaintingEnd
	}
	if r.UnderpaintingEnd != 0 {
		body["underpainting_end"] = r.UnderpaintingEnd
	}
	if r.OverpaintingStart != 0 {
		body["overpainting_start"] = r.OverpaintingStart
	}
	if r.VariationCategory != "" {
		body["variation_category"] = r.VariationCategory
	}
	if r.ReplaceSectionEnd != 0 {
		body["replace_section_end"] = r.ReplaceSectionEnd
	}
	if r.UnderpaintingStart != 0 {
		body["underpainting_start"] = r.UnderpaintingStart
	}
	if r.ReplaceSectionStart != 0 || r.Action == "replace_section" {
		body["replace_section_start"] = r.ReplaceSectionStart
	}
	if r.ReplaceSectionResultMode != "" {
		body["replace_section_result_mode"] = r.ReplaceSectionResultMode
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

// Generate Suno AI music generation API, generates 2 songs per request with extension support.
func (c *Suno) Generate(ctx context.Context, req SunoGenerateRequest) (*TaskHandle, error) {
	result, err := c.t.do(ctx, requestOpts{
		Method: "POST",
		Path:   "/suno/audios",
		Body:   req.toBody(),
	})
	if err != nil {
		return nil, err
	}
	return newTaskHandle(taskIDFrom(result), "/suno/tasks", c.t, result), nil
}

// SunoPersonaRequest is the input to suno.Persona.
type SunoPersonaRequest struct {
	// Names of singer styles.
	Name string
	// Used to create generated song IDs in the style of the singer.
	AudioID string
	// The end time of the vocal segment in the audio (seconds).
	VocalEnd float64
	// A textual description of the singer's style.
	Description string
	// The starting time (in seconds) of the vocal segment in the audio.
	VocalStart float64
	// Used to generate audio IDs in the style of new singers (vocal reference audio).
	VoxAudioID string
	// CallbackURL optionally receives the completion webhook.
	CallbackURL string
	// Extra fields merged into the request body.
	Extra map[string]any
}

func (r SunoPersonaRequest) toBody() map[string]any {
	body := map[string]any{}
	body["name"] = r.Name
	body["audio_id"] = r.AudioID
	if r.VocalEnd != 0 {
		body["vocal_end"] = r.VocalEnd
	}
	if r.Description != "" {
		body["description"] = r.Description
	}
	if r.VocalStart != 0 {
		body["vocal_start"] = r.VocalStart
	}
	if r.VoxAudioID != "" {
		body["vox_audio_id"] = r.VoxAudioID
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

// Persona Suno singer style API, set song style based on a generated song ID.
func (c *Suno) Persona(ctx context.Context, req SunoPersonaRequest) (map[string]any, error) {
	return c.t.do(ctx, requestOpts{
		Method: "POST",
		Path:   "/suno/persona",
		Body:   req.toBody(),
	})
}

// SunoMp4Request is the input to suno.Mp4.
type SunoMp4Request struct {
	// Used to obtain the song ID for the corresponding MP4 of the song.
	AudioID string
	// CallbackURL optionally receives the completion webhook.
	CallbackURL string
	// Extra fields merged into the request body.
	Extra map[string]any
}

func (r SunoMp4Request) toBody() map[string]any {
	body := map[string]any{}
	body["audio_id"] = r.AudioID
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

// Mp4 Suno MP4 API, get MP4 file link via audio_id.
func (c *Suno) Mp4(ctx context.Context, req SunoMp4Request) (map[string]any, error) {
	return c.t.do(ctx, requestOpts{
		Method: "POST",
		Path:   "/suno/mp4",
		Body:   req.toBody(),
	})
}

// SunoVoicesRequest is the input to suno.Voices.
type SunoVoicesRequest struct {
	// Publicly accessible URL for audio files used to create sound. Must be in MP3 or WAV format, at least 10 second
	AudioURL string
	// Custom voice personality name.
	Name string
	// Description information for custom voice personality.
	Description string
	// CallbackURL optionally receives the completion webhook.
	CallbackURL string
	// Extra fields merged into the request body.
	Extra map[string]any
}

func (r SunoVoicesRequest) toBody() map[string]any {
	body := map[string]any{}
	body["audio_url"] = r.AudioURL
	if r.Name != "" {
		body["name"] = r.Name
	}
	if r.Description != "" {
		body["description"] = r.Description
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

// Voices Suno Voice Clone API. Create a custom voice persona from an uploaded audio file for voice cloning in music generation.
func (c *Suno) Voices(ctx context.Context, req SunoVoicesRequest) (map[string]any, error) {
	return c.t.do(ctx, requestOpts{
		Method: "POST",
		Path:   "/suno/voices",
		Body:   req.toBody(),
	})
}

// SunoTimingRequest is the input to suno.Timing.
type SunoTimingRequest struct {
	// Need to obtain the audio ID for timing/caption data, which is the generated Suno song ID.
	AudioID string
	// CallbackURL optionally receives the completion webhook.
	CallbackURL string
	// Extra fields merged into the request body.
	Extra map[string]any
}

func (r SunoTimingRequest) toBody() map[string]any {
	body := map[string]any{}
	body["audio_id"] = r.AudioID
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

// Timing Suno timeline API, get lyrics and audio timeline of generated music.
func (c *Suno) Timing(ctx context.Context, req SunoTimingRequest) (map[string]any, error) {
	return c.t.do(ctx, requestOpts{
		Method: "POST",
		Path:   "/suno/timing",
		Body:   req.toBody(),
	})
}

// SunoVoxRequest is the input to suno.Vox.
type SunoVoxRequest struct {
	// The source audio ID used to extract human voice, which is the unique identifier of the Suno audio segment to b
	AudioID string
	// End time point for vocal extraction (unit: seconds).
	VocalEnd float64
	// The starting time point for vocal extraction (unit: seconds).
	VocalStart float64
	// Async submits without blocking; poll the returned handle. Defaults true.
	Async *bool
	// CallbackURL optionally receives the completion webhook.
	CallbackURL string
	// Extra fields merged into the request body.
	Extra map[string]any
}

func (r SunoVoxRequest) toBody() map[string]any {
	body := map[string]any{}
	body["audio_id"] = r.AudioID
	if r.VocalEnd != 0 {
		body["vocal_end"] = r.VocalEnd
	}
	if r.VocalStart != 0 {
		body["vocal_start"] = r.VocalStart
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

// Vox Suno vocal/instrumental stems API. Pass an audio_id to asynchronously produce vocal-only and instrumental-only stem files for remixing and creative re
func (c *Suno) Vox(ctx context.Context, req SunoVoxRequest) (*TaskHandle, error) {
	result, err := c.t.do(ctx, requestOpts{
		Method: "POST",
		Path:   "/suno/vox",
		Body:   req.toBody(),
	})
	if err != nil {
		return nil, err
	}
	return newTaskHandle(taskIDFrom(result), "/suno/tasks", c.t, result), nil
}

// SunoWavRequest is the input to suno.Wav.
type SunoWavRequest struct {
	// Used to obtain the existing audio ID of WAV format audio.
	AudioID string
	// Async submits without blocking; poll the returned handle. Defaults true.
	Async *bool
	// CallbackURL optionally receives the completion webhook.
	CallbackURL string
	// Extra fields merged into the request body.
	Extra map[string]any
}

func (r SunoWavRequest) toBody() map[string]any {
	body := map[string]any{}
	body["audio_id"] = r.AudioID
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

// Wav SUNO allows generating higher quality wav files based on the existing audio_id.
func (c *Suno) Wav(ctx context.Context, req SunoWavRequest) (*TaskHandle, error) {
	result, err := c.t.do(ctx, requestOpts{
		Method: "POST",
		Path:   "/suno/wav",
		Body:   req.toBody(),
	})
	if err != nil {
		return nil, err
	}
	return newTaskHandle(taskIDFrom(result), "/suno/tasks", c.t, result), nil
}

// SunoMidiRequest is the input to suno.Midi.
type SunoMidiRequest struct {
	// The source audio ID for generating MIDI will extract MIDI content based on the existing audio.
	AudioID string
	// Async submits without blocking; poll the returned handle. Defaults true.
	Async *bool
	// CallbackURL optionally receives the completion webhook.
	CallbackURL string
	// Extra fields merged into the request body.
	Extra map[string]any
}

func (r SunoMidiRequest) toBody() map[string]any {
	body := map[string]any{}
	body["audio_id"] = r.AudioID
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

// Midi Suno MIDI API, retrieve MIDI data from generated music.
func (c *Suno) Midi(ctx context.Context, req SunoMidiRequest) (*TaskHandle, error) {
	result, err := c.t.do(ctx, requestOpts{
		Method: "POST",
		Path:   "/suno/midi",
		Body:   req.toBody(),
	})
	if err != nil {
		return nil, err
	}
	return newTaskHandle(taskIDFrom(result), "/suno/tasks", c.t, result), nil
}

// SunoStyleRequest is the input to suno.Style.
type SunoStyleRequest struct {
	// Style prompts that need optimization.
	Prompt string
	// CallbackURL optionally receives the completion webhook.
	CallbackURL string
	// Extra fields merged into the request body.
	Extra map[string]any
}

func (r SunoStyleRequest) toBody() map[string]any {
	body := map[string]any{}
	body["prompt"] = r.Prompt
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

// Style SUNO allows us to input prompts to generate enhanced song styles.
func (c *Suno) Style(ctx context.Context, req SunoStyleRequest) (map[string]any, error) {
	return c.t.do(ctx, requestOpts{
		Method: "POST",
		Path:   "/suno/style",
		Body:   req.toBody(),
	})
}

// SunoLyricsRequest is the input to suno.Lyrics.
type SunoLyricsRequest struct {
	// The model used for generating lyrics has a default value of `default`, with optional values including `default
	Model string
	// Prompts for generating lyrics, describing the desired theme or style of the lyrics.
	Prompt map[string]any
	// CallbackURL optionally receives the completion webhook.
	CallbackURL string
	// Extra fields merged into the request body.
	Extra map[string]any
}

func (r SunoLyricsRequest) toBody() map[string]any {
	body := map[string]any{}
	body["model"] = r.Model
	body["prompt"] = r.Prompt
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

// Lyrics Suno lyrics generation API. Generates structured song lyrics from a prompt; supports the default and remi-v1 models.
func (c *Suno) Lyrics(ctx context.Context, req SunoLyricsRequest) (map[string]any, error) {
	return c.t.do(ctx, requestOpts{
		Method: "POST",
		Path:   "/suno/lyrics",
		Body:   req.toBody(),
	})
}

// SunoMashupLyricsRequest is the input to suno.Mashup_Lyrics.
type SunoMashupLyricsRequest struct {
	// The first paragraph of lyrics content used for mixed generation.
	LyricsA string
	// The content of the second verse for mixed-generated lyrics.
	LyricsB string
	// CallbackURL optionally receives the completion webhook.
	CallbackURL string
	// Extra fields merged into the request body.
	Extra map[string]any
}

func (r SunoMashupLyricsRequest) toBody() map[string]any {
	body := map[string]any{}
	body["lyrics_a"] = r.LyricsA
	body["lyrics_b"] = r.LyricsB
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

// MashupLyrics Suno mashup lyrics API, merge two lyrics into a blended version.
func (c *Suno) MashupLyrics(ctx context.Context, req SunoMashupLyricsRequest) (map[string]any, error) {
	return c.t.do(ctx, requestOpts{
		Method: "POST",
		Path:   "/suno/mashup-lyrics",
		Body:   req.toBody(),
	})
}

// SunoUploadRequest is the input to suno.Upload.
type SunoUploadRequest struct {
	// The CDN address (URL) for the custom audio file to be uploaded.
	AudioURL string
	// Optional voice Persona ID for standard uploads only. Associate the source audio with this voice before upload_
	PersonaID string
	// CallbackURL optionally receives the completion webhook.
	CallbackURL string
	// Extra fields merged into the request body.
	Extra map[string]any
}

func (r SunoUploadRequest) toBody() map[string]any {
	body := map[string]any{}
	body["audio_url"] = r.AudioURL
	if r.PersonaID != "" {
		body["persona_id"] = r.PersonaID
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

// Upload Suno reference audio upload API, upload audio to get an audio_id for extended generation.
func (c *Suno) Upload(ctx context.Context, req SunoUploadRequest) (map[string]any, error) {
	return c.t.do(ctx, requestOpts{
		Method: "POST",
		Path:   "/suno/upload",
		Body:   req.toBody(),
	})
}

// SunoMp3Request is the input to suno.Mp3.
type SunoMp3Request struct {
	// Suno Mp3 Audio Id
	AudioID string
	// Async submits without blocking; poll the returned handle. Defaults true.
	Async *bool
	// CallbackURL optionally receives the completion webhook.
	CallbackURL string
	// Extra fields merged into the request body.
	Extra map[string]any
}

func (r SunoMp3Request) toBody() map[string]any {
	body := map[string]any{}
	body["audio_id"] = r.AudioID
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

// Mp3 Suno Mp3
func (c *Suno) Mp3(ctx context.Context, req SunoMp3Request) (*TaskHandle, error) {
	result, err := c.t.do(ctx, requestOpts{
		Method: "POST",
		Path:   "/suno/mp3",
		Body:   req.toBody(),
	})
	if err != nil {
		return nil, err
	}
	return newTaskHandle(taskIDFrom(result), "/suno/tasks", c.t, result), nil
}

// SunoAvailabilityRequest is the input to suno.Availability.
type SunoAvailabilityRequest struct {
	// Suno audio ID from a completed task, not the task ID.
	AudioID string
	// Persona ID; use its original application, caller identity and a supported route. Supply exactly one ID.
	PersonaID string
	// CallbackURL optionally receives the completion webhook.
	CallbackURL string
	// Extra fields merged into the request body.
	Extra map[string]any
}

func (r SunoAvailabilityRequest) toBody() map[string]any {
	body := map[string]any{}
	if r.AudioID != "" {
		body["audio_id"] = r.AudioID
	}
	if r.PersonaID != "" {
		body["persona_id"] = r.PersonaID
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

// Availability Check Suno audio or persona availability.
func (c *Suno) Availability(ctx context.Context, req SunoAvailabilityRequest) (map[string]any, error) {
	return c.t.do(ctx, requestOpts{
		Method: "POST",
		Path:   "/suno/availability",
		Body:   req.toBody(),
	})
}

// SunoCreateCustomModelRequest is the input to suno.CreateCustomModel.
type SunoCreateCustomModelRequest struct {
	// Suno Custom Models Name
	Name string
	// Suno Custom Models Audio Urls
	AudioURLs []string
	// optional
	IdempotencyKey string
	// CallbackURL optionally receives the completion webhook.
	CallbackURL string
	// Extra fields merged into the request body.
	Extra map[string]any
}

func (r SunoCreateCustomModelRequest) toBody() map[string]any {
	body := map[string]any{}
	body["name"] = r.Name
	body["audio_urls"] = r.AudioURLs
	body["action"] = "create"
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

// CreateCustomModel Suno Beta create operation on /suno/custom-models.
func (c *Suno) CreateCustomModel(ctx context.Context, req SunoCreateCustomModelRequest) (map[string]any, error) {
	return c.t.do(ctx, requestOpts{
		Method: "POST",
		Path:   "/suno/custom-models",
		Body:   req.toBody(),
		ExtraHeaders: func() map[string]string {
			headers := map[string]string{}
			if req.IdempotencyKey != "" {
				headers["Idempotency-Key"] = req.IdempotencyKey
			}
			return headers
		}(),
	})
}

// SunoGenerateWithCustomModelRequest is the input to suno.GenerateWithCustomModel.
type SunoGenerateWithCustomModelRequest struct {
	// Suno Custom Models Id
	ID string
	// Suno Custom Models Lyric
	Lyric string
	// Suno Custom Models Lyric Prompt
	LyricPrompt string
	// Suno Custom Models Style
	Style string
	// Suno Custom Models Negative Tags
	NegativeTags string
	// Suno Custom Models Title
	Title string
	// Suno Custom Models Instrumental
	Instrumental *bool
	// optional
	VocalGender string
	// optional
	Weirdness *float64
	// optional
	StyleInfluence *float64
	// optional
	Duration *int
	// Async submits without blocking; poll the returned handle. The API default applies when omitted.
	Async *bool
	// CallbackURL optionally receives the completion webhook.
	CallbackURL string
	// Extra fields merged into the request body.
	Extra map[string]any
}

func (r SunoGenerateWithCustomModelRequest) toBody() map[string]any {
	body := map[string]any{}
	body["id"] = r.ID
	if r.Lyric != "" {
		body["lyric"] = r.Lyric
	}
	if r.LyricPrompt != "" {
		body["lyric_prompt"] = r.LyricPrompt
	}
	if r.Style != "" {
		body["style"] = r.Style
	}
	if r.NegativeTags != "" {
		body["negative_tags"] = r.NegativeTags
	}
	if r.Title != "" {
		body["title"] = r.Title
	}
	if r.Instrumental != nil {
		body["instrumental"] = *r.Instrumental
	}
	if r.VocalGender != "" {
		body["vocal_gender"] = r.VocalGender
	}
	if r.Weirdness != nil {
		body["weirdness"] = *r.Weirdness
	}
	if r.StyleInfluence != nil {
		body["style_influence"] = *r.StyleInfluence
	}
	if r.Duration != nil {
		body["duration"] = *r.Duration
	}
	if r.Async != nil {
		body["async"] = *r.Async
	}
	body["action"] = "generate"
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

// GenerateWithCustomModel Suno Beta generate operation on /suno/custom-models.
func (c *Suno) GenerateWithCustomModel(ctx context.Context, req SunoGenerateWithCustomModelRequest) (*TaskHandle, error) {
	result, err := c.t.do(ctx, requestOpts{
		Method: "POST",
		Path:   "/suno/custom-models",
		Body:   req.toBody(),
	})
	if err != nil {
		return nil, err
	}
	return newTaskHandle(taskIDFrom(result), "/suno/tasks", c.t, result), nil
}

// SunoGetCustomModelRequest is the input to suno.GetCustomModel.
type SunoGetCustomModelRequest struct {
	// required
	ID string
	// Extra fields merged into the request body.
	Extra map[string]any
}

func (r SunoGetCustomModelRequest) toBody() map[string]any {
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

// GetCustomModel Suno Beta retrieve operation on /suno/custom-models.
func (c *Suno) GetCustomModel(ctx context.Context, req SunoGetCustomModelRequest) (map[string]any, error) {
	return c.t.do(ctx, requestOpts{
		Method: "POST",
		Path:   "/suno/custom-models",
		Body:   req.toBody(),
	})
}

// SunoListCustomModelsRequest is the input to suno.ListCustomModels.
type SunoListCustomModelsRequest struct {
	// optional
	Limit *int
	// optional
	Offset *int
	// optional
	Status string
	// Extra fields merged into the request body.
	Extra map[string]any
}

func (r SunoListCustomModelsRequest) toBody() map[string]any {
	body := map[string]any{}
	if r.Limit != nil {
		body["limit"] = *r.Limit
	}
	if r.Offset != nil {
		body["offset"] = *r.Offset
	}
	if r.Status != "" {
		body["status"] = r.Status
	}
	body["action"] = "retrieve_batch"
	for k, v := range r.Extra {
		if _, exists := body[k]; !exists {
			body[k] = v
		}
	}
	return body
}

// ListCustomModels Suno Beta retrieve_batch operation on /suno/custom-models.
func (c *Suno) ListCustomModels(ctx context.Context, req SunoListCustomModelsRequest) (map[string]any, error) {
	return c.t.do(ctx, requestOpts{
		Method: "POST",
		Path:   "/suno/custom-models",
		Body:   req.toBody(),
	})
}

// SunoArchiveCustomModelRequest is the input to suno.ArchiveCustomModel.
type SunoArchiveCustomModelRequest struct {
	// required
	ID string
	// Extra fields merged into the request body.
	Extra map[string]any
}

func (r SunoArchiveCustomModelRequest) toBody() map[string]any {
	body := map[string]any{}
	body["id"] = r.ID
	body["action"] = "delete"
	for k, v := range r.Extra {
		if _, exists := body[k]; !exists {
			body[k] = v
		}
	}
	return body
}

// ArchiveCustomModel Suno Beta delete operation on /suno/custom-models.
func (c *Suno) ArchiveCustomModel(ctx context.Context, req SunoArchiveCustomModelRequest) (map[string]any, error) {
	return c.t.do(ctx, requestOpts{
		Method: "POST",
		Path:   "/suno/custom-models",
		Body:   req.toBody(),
	})
}

// SunoCreateProjectRequest is the input to suno.CreateProject.
type SunoCreateProjectRequest struct {
	// Suno Projects Param Create Title
	Title string
	// Caller-supplied key for this project operation. Reuse it with the original payload.
	IdempotencyKey string
	// Extra fields merged into the request body.
	Extra map[string]any
}

func (r SunoCreateProjectRequest) toBody() map[string]any {
	body := map[string]any{}
	body["title"] = r.Title
	body["action"] = "create"
	for k, v := range r.Extra {
		if _, exists := body[k]; !exists {
			body[k] = v
		}
	}
	return body
}

// CreateProject Suno Beta create operation on /suno/projects.
func (c *Suno) CreateProject(ctx context.Context, req SunoCreateProjectRequest) (map[string]any, error) {
	if strings.TrimSpace(req.IdempotencyKey) == "" {
		return nil, &ValidationError{&APIError{Message: "Idempotency-Key must be supplied for this operation", ErrCode: "bad_request"}}
	}
	return c.t.do(ctx, requestOpts{
		Method: "POST",
		Path:   "/suno/projects",
		Body:   req.toBody(),
		ExtraHeaders: func() map[string]string {
			headers := map[string]string{}
			if req.IdempotencyKey != "" {
				headers["Idempotency-Key"] = req.IdempotencyKey
			}
			return headers
		}(),
	})
}

// SunoGetProjectRequest is the input to suno.GetProject.
type SunoGetProjectRequest struct {
	// Suno Projects Param Id
	ID string
	// Caller-supplied key for this project operation. Reuse it with the original payload.
	IdempotencyKey string
	// Extra fields merged into the request body.
	Extra map[string]any
}

func (r SunoGetProjectRequest) toBody() map[string]any {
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

// GetProject Suno Beta retrieve operation on /suno/projects.
func (c *Suno) GetProject(ctx context.Context, req SunoGetProjectRequest) (map[string]any, error) {
	return c.t.do(ctx, requestOpts{
		Method: "POST",
		Path:   "/suno/projects",
		Body:   req.toBody(),
		ExtraHeaders: func() map[string]string {
			headers := map[string]string{}
			if req.IdempotencyKey != "" {
				headers["Idempotency-Key"] = req.IdempotencyKey
			}
			return headers
		}(),
	})
}

// SunoSaveProjectRequest is the input to suno.SaveProject.
type SunoSaveProjectRequest struct {
	// Suno Projects Param Id
	ID string
	// Suno Projects Param State
	State map[string]any
	// Caller-supplied key for this project operation. Reuse it with the original payload.
	IdempotencyKey string
	// Suno Projects Initial Save
	VersionID string
	// Suno Projects Param Save Title
	Title string
	// Extra fields merged into the request body.
	Extra map[string]any
}

func (r SunoSaveProjectRequest) toBody() map[string]any {
	body := map[string]any{}
	body["id"] = r.ID
	body["state"] = r.State
	if r.VersionID != "" {
		body["version_id"] = r.VersionID
	}
	if r.Title != "" {
		body["title"] = r.Title
	}
	body["action"] = "save"
	for k, v := range r.Extra {
		if _, exists := body[k]; !exists {
			body[k] = v
		}
	}
	return body
}

// SaveProject Suno Beta save operation on /suno/projects.
func (c *Suno) SaveProject(ctx context.Context, req SunoSaveProjectRequest) (map[string]any, error) {
	if strings.TrimSpace(req.IdempotencyKey) == "" {
		return nil, &ValidationError{&APIError{Message: "Idempotency-Key must be supplied for this operation", ErrCode: "bad_request"}}
	}
	return c.t.do(ctx, requestOpts{
		Method: "POST",
		Path:   "/suno/projects",
		Body:   req.toBody(),
		ExtraHeaders: func() map[string]string {
			headers := map[string]string{}
			if req.IdempotencyKey != "" {
				headers["Idempotency-Key"] = req.IdempotencyKey
			}
			return headers
		}(),
	})
}

// SunoUploadProjectAudioRequest is the input to suno.UploadProjectAudio.
type SunoUploadProjectAudioRequest struct {
	// Suno Projects Param Id
	ID string
	// Suno Projects Param Version Id
	VersionID string
	// Suno Projects Param Audio Url
	AudioURL string
	// Caller-supplied key for this project operation. Reuse it with the original payload.
	IdempotencyKey string
	// Async submits without blocking; poll the returned handle. Defaults true.
	Async *bool
	// CallbackURL optionally receives the completion webhook.
	CallbackURL string
	// Extra fields merged into the request body.
	Extra map[string]any
}

func (r SunoUploadProjectAudioRequest) toBody() map[string]any {
	body := map[string]any{}
	body["id"] = r.ID
	body["version_id"] = r.VersionID
	body["audio_url"] = r.AudioURL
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

// UploadProjectAudio Suno Beta upload operation on /suno/projects.
func (c *Suno) UploadProjectAudio(ctx context.Context, req SunoUploadProjectAudioRequest) (*TaskHandle, error) {
	if strings.TrimSpace(req.IdempotencyKey) == "" {
		return nil, &ValidationError{&APIError{Message: "Idempotency-Key must be supplied for this operation", ErrCode: "bad_request"}}
	}
	result, err := c.t.do(ctx, requestOpts{
		Method: "POST",
		Path:   "/suno/projects",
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
	return newTaskHandle(taskIDFrom(result), "/suno/tasks", c.t, result), nil
}

// SunoAddProjectTrackRequest is the input to suno.AddProjectTrack.
type SunoAddProjectTrackRequest struct {
	// Suno Projects Param Id
	ID string
	// Suno Projects Param Version Id
	VersionID string
	// Suno Projects Param Audio Id
	AudioID string
	// Caller-supplied key for this project operation. Reuse it with the original payload.
	IdempotencyKey string
	// Suno Projects Param Track Name
	Name string
	// Suno Projects Param Add Start Beats
	StartBeats *float64
	// Suno Projects Param Add End Beats
	EndBeats *float64
	// Suno Projects Param Gain
	Gain *float64
	// Suno Projects Param Add Title
	Title string
	// Suno Projects Param Color
	Color string
	// Async submits without blocking; poll the returned handle. Defaults true.
	Async *bool
	// CallbackURL optionally receives the completion webhook.
	CallbackURL string
	// Extra fields merged into the request body.
	Extra map[string]any
}

func (r SunoAddProjectTrackRequest) toBody() map[string]any {
	body := map[string]any{}
	body["id"] = r.ID
	body["version_id"] = r.VersionID
	body["audio_id"] = r.AudioID
	if r.Name != "" {
		body["name"] = r.Name
	}
	if r.StartBeats != nil {
		body["start_beats"] = *r.StartBeats
	}
	if r.EndBeats != nil {
		body["end_beats"] = *r.EndBeats
	}
	if r.Gain != nil {
		body["gain"] = *r.Gain
	}
	if r.Title != "" {
		body["title"] = r.Title
	}
	if r.Color != "" {
		body["color"] = r.Color
	}
	body["async"] = true
	if r.Async != nil {
		body["async"] = *r.Async
	}
	body["action"] = "add_track"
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

// AddProjectTrack Suno Beta add_track operation on /suno/projects.
func (c *Suno) AddProjectTrack(ctx context.Context, req SunoAddProjectTrackRequest) (*TaskHandle, error) {
	if strings.TrimSpace(req.IdempotencyKey) == "" {
		return nil, &ValidationError{&APIError{Message: "Idempotency-Key must be supplied for this operation", ErrCode: "bad_request"}}
	}
	result, err := c.t.do(ctx, requestOpts{
		Method: "POST",
		Path:   "/suno/projects",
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
	return newTaskHandle(taskIDFrom(result), "/suno/tasks", c.t, result), nil
}

// SunoGenerateProjectTrackRequest is the input to suno.GenerateProjectTrack.
type SunoGenerateProjectTrackRequest struct {
	// Suno Projects Param Id
	ID string
	// Suno Projects Param Version Id
	VersionID string
	// Suno Projects Param Source Audio Id
	SourceAudioID string
	// Suno Projects Param Model
	Model string
	// Suno Projects Param Start Seconds
	StartSeconds float64
	// Suno Projects Param End Seconds
	EndSeconds float64
	// Suno Projects Param Render Audio Id
	RenderAudioID string
	// Suno Projects Param Stem Control Tags
	StemControlTags string
	// Caller-supplied key for this project operation. Reuse it with the original payload.
	IdempotencyKey string
	// Suno Projects Param Candidate Title
	Title string
	// Suno Projects Param Tags
	Tags string
	// Suno Projects Param Generate Prompt
	Prompt string
	// Suno Projects Param Negative Tags
	NegativeTags string
	// Suno Projects Param Instrumental
	Instrumental *bool
	// Suno Projects Param Vocal Gender
	VocalGender string
	// Async submits without blocking; poll the returned handle. Defaults true.
	Async *bool
	// CallbackURL optionally receives the completion webhook.
	CallbackURL string
	// Extra fields merged into the request body.
	Extra map[string]any
}

func (r SunoGenerateProjectTrackRequest) toBody() map[string]any {
	body := map[string]any{}
	body["id"] = r.ID
	body["version_id"] = r.VersionID
	body["source_audio_id"] = r.SourceAudioID
	body["model"] = r.Model
	body["start_seconds"] = r.StartSeconds
	body["end_seconds"] = r.EndSeconds
	body["render_audio_id"] = r.RenderAudioID
	body["stem_control_tags"] = r.StemControlTags
	if r.Title != "" {
		body["title"] = r.Title
	}
	if r.Tags != "" {
		body["tags"] = r.Tags
	}
	if r.Prompt != "" {
		body["prompt"] = r.Prompt
	}
	if r.NegativeTags != "" {
		body["negative_tags"] = r.NegativeTags
	}
	if r.Instrumental != nil {
		body["instrumental"] = *r.Instrumental
	}
	if r.VocalGender != "" {
		body["vocal_gender"] = r.VocalGender
	}
	body["async"] = true
	if r.Async != nil {
		body["async"] = *r.Async
	}
	body["action"] = "generate_track"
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

// GenerateProjectTrack Suno Beta generate_track operation on /suno/projects.
func (c *Suno) GenerateProjectTrack(ctx context.Context, req SunoGenerateProjectTrackRequest) (*TaskHandle, error) {
	if strings.TrimSpace(req.IdempotencyKey) == "" {
		return nil, &ValidationError{&APIError{Message: "Idempotency-Key must be supplied for this operation", ErrCode: "bad_request"}}
	}
	result, err := c.t.do(ctx, requestOpts{
		Method: "POST",
		Path:   "/suno/projects",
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
	return newTaskHandle(taskIDFrom(result), "/suno/tasks", c.t, result), nil
}

// SunoReplaceProjectSectionRequest is the input to suno.ReplaceProjectSection.
type SunoReplaceProjectSectionRequest struct {
	// Suno Projects Param Id
	ID string
	// Suno Projects Param Version Id
	VersionID string
	// Suno Projects Param Source Audio Id
	SourceAudioID string
	// Suno Projects Param Model
	Model string
	// Suno Projects Param Start Seconds
	StartSeconds float64
	// Suno Projects Param End Seconds
	EndSeconds float64
	// Caller-supplied key for this project operation. Reuse it with the original payload.
	IdempotencyKey string
	// Suno Projects Param Candidate Title
	Title string
	// Suno Projects Param Tags
	Tags string
	// Suno Projects Param Replace Prompt
	Prompt string
	// Suno Projects Param Replacement Lyrics
	ReplacementLyrics string
	// Suno Projects Param Fixed
	Fixed *bool
	// Suno Projects Param Negative Tags
	NegativeTags string
	// Async submits without blocking; poll the returned handle. Defaults true.
	Async *bool
	// CallbackURL optionally receives the completion webhook.
	CallbackURL string
	// Extra fields merged into the request body.
	Extra map[string]any
}

func (r SunoReplaceProjectSectionRequest) toBody() map[string]any {
	body := map[string]any{}
	body["id"] = r.ID
	body["version_id"] = r.VersionID
	body["source_audio_id"] = r.SourceAudioID
	body["model"] = r.Model
	body["start_seconds"] = r.StartSeconds
	body["end_seconds"] = r.EndSeconds
	if r.Title != "" {
		body["title"] = r.Title
	}
	if r.Tags != "" {
		body["tags"] = r.Tags
	}
	if r.Prompt != "" {
		body["prompt"] = r.Prompt
	}
	if r.ReplacementLyrics != "" {
		body["replacement_lyrics"] = r.ReplacementLyrics
	}
	if r.Fixed != nil {
		body["fixed"] = *r.Fixed
	}
	if r.NegativeTags != "" {
		body["negative_tags"] = r.NegativeTags
	}
	body["async"] = true
	if r.Async != nil {
		body["async"] = *r.Async
	}
	body["action"] = "replace_section"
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

// ReplaceProjectSection Suno Beta replace_section operation on /suno/projects.
func (c *Suno) ReplaceProjectSection(ctx context.Context, req SunoReplaceProjectSectionRequest) (*TaskHandle, error) {
	if strings.TrimSpace(req.IdempotencyKey) == "" {
		return nil, &ValidationError{&APIError{Message: "Idempotency-Key must be supplied for this operation", ErrCode: "bad_request"}}
	}
	result, err := c.t.do(ctx, requestOpts{
		Method: "POST",
		Path:   "/suno/projects",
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
	return newTaskHandle(taskIDFrom(result), "/suno/tasks", c.t, result), nil
}

// SunoCommitProjectCandidateRequest is the input to suno.CommitProjectCandidate.
type SunoCommitProjectCandidateRequest struct {
	// Suno Projects Param Id
	ID string
	// Suno Projects Param Version Id
	VersionID string
	// Suno Projects Param Operation Id
	OperationID string
	// Suno Projects Param Candidate Id
	CandidateID string
	// Suno Projects Candidate Placement
	TrackID string
	// Caller-supplied key for this project operation. Reuse it with the original payload.
	IdempotencyKey string
	// Suno Projects Param Commit Start Beats
	StartBeats *float64
	// Suno Projects Param Commit End Beats
	EndBeats *float64
	// Suno Projects Param Clip Name
	Name string
	// Suno Projects Param Gain
	Gain *float64
	// Async submits without blocking; poll the returned handle. Defaults true.
	Async *bool
	// CallbackURL optionally receives the completion webhook.
	CallbackURL string
	// Extra fields merged into the request body.
	Extra map[string]any
}

func (r SunoCommitProjectCandidateRequest) toBody() map[string]any {
	body := map[string]any{}
	body["id"] = r.ID
	body["version_id"] = r.VersionID
	body["operation_id"] = r.OperationID
	body["candidate_id"] = r.CandidateID
	body["track_id"] = r.TrackID
	if r.StartBeats != nil {
		body["start_beats"] = *r.StartBeats
	}
	if r.EndBeats != nil {
		body["end_beats"] = *r.EndBeats
	}
	if r.Name != "" {
		body["name"] = r.Name
	}
	if r.Gain != nil {
		body["gain"] = *r.Gain
	}
	body["async"] = true
	if r.Async != nil {
		body["async"] = *r.Async
	}
	body["action"] = "commit_candidate"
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

// CommitProjectCandidate Suno Beta commit_candidate operation on /suno/projects.
func (c *Suno) CommitProjectCandidate(ctx context.Context, req SunoCommitProjectCandidateRequest) (*TaskHandle, error) {
	if strings.TrimSpace(req.IdempotencyKey) == "" {
		return nil, &ValidationError{&APIError{Message: "Idempotency-Key must be supplied for this operation", ErrCode: "bad_request"}}
	}
	result, err := c.t.do(ctx, requestOpts{
		Method: "POST",
		Path:   "/suno/projects",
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
	return newTaskHandle(taskIDFrom(result), "/suno/tasks", c.t, result), nil
}

// SunoRemoveProjectTrackRequest is the input to suno.RemoveProjectTrack.
type SunoRemoveProjectTrackRequest struct {
	// Suno Projects Param Id
	ID string
	// Suno Projects Param Version Id
	VersionID string
	// Suno Projects Param Remove Track Id
	TrackID string
	// Caller-supplied key for this project operation. Reuse it with the original payload.
	IdempotencyKey string
	// Extra fields merged into the request body.
	Extra map[string]any
}

func (r SunoRemoveProjectTrackRequest) toBody() map[string]any {
	body := map[string]any{}
	body["id"] = r.ID
	body["version_id"] = r.VersionID
	body["track_id"] = r.TrackID
	body["action"] = "remove_track"
	for k, v := range r.Extra {
		if _, exists := body[k]; !exists {
			body[k] = v
		}
	}
	return body
}

// RemoveProjectTrack Suno Beta remove_track operation on /suno/projects.
func (c *Suno) RemoveProjectTrack(ctx context.Context, req SunoRemoveProjectTrackRequest) (map[string]any, error) {
	if strings.TrimSpace(req.IdempotencyKey) == "" {
		return nil, &ValidationError{&APIError{Message: "Idempotency-Key must be supplied for this operation", ErrCode: "bad_request"}}
	}
	return c.t.do(ctx, requestOpts{
		Method: "POST",
		Path:   "/suno/projects",
		Body:   req.toBody(),
		ExtraHeaders: func() map[string]string {
			headers := map[string]string{}
			if req.IdempotencyKey != "" {
				headers["Idempotency-Key"] = req.IdempotencyKey
			}
			return headers
		}(),
	})
}

// SunoRenderProjectRequest is the input to suno.RenderProject.
type SunoRenderProjectRequest struct {
	// Suno Projects Param Id
	ID string
	// Suno Projects Param Version Id
	VersionID string
	// Suno Projects Param Render Title
	Title string
	// Caller-supplied key for this project operation. Reuse it with the original payload.
	IdempotencyKey string
	// Suno Projects Param Render Lyrics
	Lyrics string
	// Suno Projects Param Tags
	Tags string
	// Suno Projects Param Render Start Beats
	StartBeats *float64
	// Suno Projects Param Render End Beats
	EndBeats *float64
	// Async submits without blocking; poll the returned handle. Defaults true.
	Async *bool
	// CallbackURL optionally receives the completion webhook.
	CallbackURL string
	// Extra fields merged into the request body.
	Extra map[string]any
}

func (r SunoRenderProjectRequest) toBody() map[string]any {
	body := map[string]any{}
	body["id"] = r.ID
	body["version_id"] = r.VersionID
	body["title"] = r.Title
	if r.Lyrics != "" {
		body["lyrics"] = r.Lyrics
	}
	if r.Tags != "" {
		body["tags"] = r.Tags
	}
	if r.StartBeats != nil {
		body["start_beats"] = *r.StartBeats
	}
	if r.EndBeats != nil {
		body["end_beats"] = *r.EndBeats
	}
	body["async"] = true
	if r.Async != nil {
		body["async"] = *r.Async
	}
	body["action"] = "render"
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

// RenderProject Suno Beta render operation on /suno/projects.
func (c *Suno) RenderProject(ctx context.Context, req SunoRenderProjectRequest) (*TaskHandle, error) {
	if strings.TrimSpace(req.IdempotencyKey) == "" {
		return nil, &ValidationError{&APIError{Message: "Idempotency-Key must be supplied for this operation", ErrCode: "bad_request"}}
	}
	result, err := c.t.do(ctx, requestOpts{
		Method: "POST",
		Path:   "/suno/projects",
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
	return newTaskHandle(taskIDFrom(result), "/suno/tasks", c.t, result), nil
}
