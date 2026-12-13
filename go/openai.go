package acedatacloud

import (
	"bytes"
	"context"
	"encoding/json"
	"errors"
	"mime"
	"mime/multipart"
	"net/http"
	"net/textproto"
)

// OpenAIImageModel identifies a model supported by OpenAI image endpoints.
type OpenAIImageModel = string

const (
	// Deprecated: use a currently published image model for new requests.
	OpenAIImageModelDallE2 OpenAIImageModel = "dall-e-2"
	// Deprecated: use a currently published image model for new requests.
	OpenAIImageModelDallE3 OpenAIImageModel = "dall-e-3"
	// Deprecated: use a currently published image model for new requests.
	OpenAIImageModelGPTImage1 OpenAIImageModel = "gpt-image-1"
	// Deprecated: use a currently published image model for new requests.
	OpenAIImageModelGPTImage15                 OpenAIImageModel = "gpt-image-1.5"
	OpenAIImageModelGPTImage2                  OpenAIImageModel = "gpt-image-2"
	OpenAIImageModelGPTImage25Flare            OpenAIImageModel = "gpt-image-2.5-flare"
	OpenAIImageModelGPTImage26Flare            OpenAIImageModel = "gpt-image-2.6-flare"
	OpenAIImageModelGPTImage25FlareReverse     OpenAIImageModel = "gpt-image-2.5-flare:reverse"
	OpenAIImageModelGPTImage26FlareReverse     OpenAIImageModel = "gpt-image-2.6-flare:reverse"
	OpenAIImageModelGPTImage25FlareOfficial    OpenAIImageModel = "gpt-image-2.5-flare:official"
	OpenAIImageModelGPTImage26FlareOfficial    OpenAIImageModel = "gpt-image-2.6-flare:official"
	OpenAIImageModelGPTImage25Sunburst         OpenAIImageModel = "gpt-image-2.5-sunburst"
	OpenAIImageModelGPTImage26Sunburst         OpenAIImageModel = "gpt-image-2.6-sunburst"
	OpenAIImageModelGPTImage25SunburstReverse  OpenAIImageModel = "gpt-image-2.5-sunburst:reverse"
	OpenAIImageModelGPTImage26SunburstReverse  OpenAIImageModel = "gpt-image-2.6-sunburst:reverse"
	OpenAIImageModelGPTImage25SunburstOfficial OpenAIImageModel = "gpt-image-2.5-sunburst:official"
	OpenAIImageModelGPTImage26SunburstOfficial OpenAIImageModel = "gpt-image-2.6-sunburst:official"
	OpenAIImageModelGPTImage2Reverse           OpenAIImageModel = "gpt-image-2:reverse"
	OpenAIImageModelGPTImage2Official          OpenAIImageModel = "gpt-image-2:official"
	OpenAIImageModelNanoBanana                 OpenAIImageModel = "nano-banana"
	OpenAIImageModelNanoBanana2Lite            OpenAIImageModel = "nano-banana-2-lite"
	OpenAIImageModelNanoBanana2                OpenAIImageModel = "nano-banana-2"
	OpenAIImageModelNanoBanana21               OpenAIImageModel = "nano-banana-2.1"
	OpenAIImageModelNanoBananaPro              OpenAIImageModel = "nano-banana-pro"
)

// ChatCompletionRequest is the input to OpenAI chat.completions.create.
//
// The struct exposes the common fields explicitly and an “Extra“ map
// for forward-compatible fields (tools, response_format, etc.).
type ChatCompletionRequest struct {
	Model       string           `json:"model"`
	Messages    []map[string]any `json:"messages"`
	Stream      bool             `json:"stream,omitempty"`
	MaxTokens   int              `json:"max_tokens,omitempty"`
	Temperature *float64         `json:"temperature,omitempty"`
	TopP        *float64         `json:"top_p,omitempty"`

	// Extra is merged into the request body. Keys here take precedence
	// over nothing — they are only added if the explicit field is zero.
	Extra map[string]any `json:"-"`
}

func (r ChatCompletionRequest) toBody() map[string]any {
	body := map[string]any{
		"model":    r.Model,
		"messages": r.Messages,
	}
	if r.Stream {
		body["stream"] = true
	}
	if r.MaxTokens > 0 {
		body["max_tokens"] = r.MaxTokens
	}
	if r.Temperature != nil {
		body["temperature"] = *r.Temperature
	}
	if r.TopP != nil {
		body["top_p"] = *r.TopP
	}
	for k, v := range r.Extra {
		if _, exists := body[k]; !exists {
			body[k] = v
		}
	}
	return body
}

// ResponsesRequest is the input to OpenAI responses.create.
type ResponsesRequest struct {
	Model  string         `json:"model"`
	Input  any            `json:"input"`
	Stream bool           `json:"stream,omitempty"`
	Extra  map[string]any `json:"-"`
}

func (r ResponsesRequest) toBody() map[string]any {
	body := map[string]any{"model": r.Model, "input": r.Input}
	if r.Stream {
		body["stream"] = true
	}
	for k, v := range r.Extra {
		if _, exists := body[k]; !exists {
			body[k] = v
		}
	}
	return body
}

// OpenAIResource groups the OpenAI-compatible endpoints.
type OpenAIResource struct {
	t *transport
}

// Chat returns the chat sub-namespace.
func (o *OpenAIResource) Chat() *OpenAIChat { return &OpenAIChat{t: o.t} }

// Responses returns the responses sub-namespace.
func (o *OpenAIResource) Responses() *OpenAIResponses {
	return &OpenAIResponses{t: o.t, path: "/openai/responses"}
}

// Images returns the OpenAI-compatible image sub-namespace.
func (o *OpenAIResource) Images() *OpenAIImages { return &OpenAIImages{t: o.t} }

// Embeddings returns the OpenAI-compatible embeddings sub-namespace.
func (o *OpenAIResource) Embeddings() *OpenAIEmbeddings { return &OpenAIEmbeddings{t: o.t} }

// Tasks returns the OpenAI image task sub-namespace.
func (o *OpenAIResource) Tasks() *OpenAITasks { return &OpenAITasks{t: o.t} }

// OpenAIEmbeddingsRequest holds the inputs for creating embeddings.
type OpenAIEmbeddingsRequest struct {
	Model string `json:"model"`
	// Input accepts text, batches of text, token IDs, or batches of token IDs.
	Input          any    `json:"input"`
	EncodingFormat string `json:"encoding_format,omitempty"`
	Dimensions     *int   `json:"dimensions,omitempty"`
}

// OpenAIEmbeddings exposes the OpenAI-compatible embeddings endpoint.
type OpenAIEmbeddings struct{ t *transport }

// Create returns embeddings for the given input.
func (e *OpenAIEmbeddings) Create(ctx context.Context, req OpenAIEmbeddingsRequest) (map[string]any, error) {
	return e.t.do(ctx, requestOpts{Method: "POST", Path: "/openai/embeddings", Body: req})
}

// OpenAITaskRetrieveRequest selects a single image task by its ID or trace ID.
type OpenAITaskRetrieveRequest struct {
	ID      string `json:"id,omitempty"`
	TraceID string `json:"trace_id,omitempty"`
}

// OpenAITaskBatchRequest selects image tasks and controls pagination.
type OpenAITaskBatchRequest struct {
	IDs           []string `json:"ids,omitempty"`
	TraceIDs      []string `json:"trace_ids,omitempty"`
	ApplicationID string   `json:"application_id,omitempty"`
	UserID        string   `json:"user_id,omitempty"`
	Type          string   `json:"type,omitempty"`
	Offset        *int     `json:"offset,omitempty"`
	Limit         *int     `json:"limit,omitempty"`
	// CreatedAtMin and CreatedAtMax are Unix timestamps in seconds.
	CreatedAtMin *float64 `json:"created_at_min,omitempty"`
	CreatedAtMax *float64 `json:"created_at_max,omitempty"`
	CountMode    string   `json:"count_mode,omitempty"`
}

// OpenAITasks exposes image task lookup and batch retrieval.
type OpenAITasks struct{ t *transport }

// Retrieve looks up a single image task by its original ID or trace ID.
func (t *OpenAITasks) Retrieve(ctx context.Context, req OpenAITaskRetrieveRequest) (map[string]any, error) {
	body := struct {
		Action string `json:"action"`
		OpenAITaskRetrieveRequest
	}{"retrieve", req}
	return t.t.do(ctx, requestOpts{Method: "POST", Path: endpointFor("openai"), Body: body})
}

// RetrieveBatch looks up image tasks with the supplied selectors and filters.
func (t *OpenAITasks) RetrieveBatch(ctx context.Context, req OpenAITaskBatchRequest) (map[string]any, error) {
	body := struct {
		Action string `json:"action"`
		OpenAITaskBatchRequest
	}{"retrieve_batch", req}
	return t.t.do(ctx, requestOpts{Method: "POST", Path: endpointFor("openai"), Body: body})
}

// OpenAIImageRequest is the JSON input for OpenAI-compatible image endpoints.
type OpenAIImageRequest struct {
	Model             OpenAIImageModel `json:"model"`
	Prompt            string           `json:"prompt"`
	Image             any              `json:"image,omitempty"`
	Background        string           `json:"background,omitempty"`
	Moderation        string           `json:"moderation,omitempty"`
	N                 *int             `json:"n,omitempty"`
	OutputCompression *int             `json:"output_compression,omitempty"`
	OutputFormat      string           `json:"output_format,omitempty"`
	PartialImages     *int             `json:"partial_images,omitempty"`
	Size              string           `json:"size,omitempty"`
	Quality           string           `json:"quality,omitempty"`
	ResponseFormat    string           `json:"response_format,omitempty"`
	Style             string           `json:"style,omitempty"`
	CallbackURL       string           `json:"callback_url,omitempty"`
	Async             *bool            `json:"async,omitempty"`
	FrameCount        int              `json:"frame_count,omitempty"`
	FrameDurationMS   int              `json:"frame_duration_ms,omitempty"`
	Complexity        string           `json:"complexity,omitempty"`
	Markup            any              `json:"markup,omitempty"`
	InputFidelity     string           `json:"input_fidelity,omitempty"`
	// Extra supplies additional request fields. Explicit values above take precedence.
	Extra map[string]any `json:"-"`
}

func (r OpenAIImageRequest) toBody() map[string]any {
	body := map[string]any{"model": r.Model, "prompt": r.Prompt}
	for key, value := range map[string]string{
		"background": r.Background, "moderation": r.Moderation, "output_format": r.OutputFormat,
		"size": r.Size, "quality": r.Quality, "response_format": r.ResponseFormat, "style": r.Style,
		"callback_url": r.CallbackURL, "complexity": r.Complexity, "input_fidelity": r.InputFidelity,
	} {
		if value != "" {
			body[key] = value
		}
	}
	for key, value := range map[string]*int{
		"n": r.N, "output_compression": r.OutputCompression, "partial_images": r.PartialImages,
	} {
		if value != nil {
			body[key] = *value
		}
	}
	if r.Async != nil {
		body["async"] = *r.Async
	}
	if r.FrameCount != 0 {
		body["frame_count"] = r.FrameCount
	}
	if r.FrameDurationMS != 0 {
		body["frame_duration_ms"] = r.FrameDurationMS
	}
	if r.Markup != nil {
		body["markup"] = r.Markup
	}
	if r.Image != nil {
		body["image"] = r.Image
	}
	for k, v := range r.Extra {
		if _, exists := body[k]; !exists {
			body[k] = v
		}
	}
	return body
}

// OpenAIImages exposes the OpenAI-compatible image generation and editing endpoints.
type OpenAIImages struct{ t *transport }

// Generate creates images from a text prompt.
func (i *OpenAIImages) Generate(ctx context.Context, req OpenAIImageRequest) (map[string]any, error) {
	return i.t.do(ctx, requestOpts{Method: "POST", Path: "/openai/images/generations", Body: req.toBody()})
}

// Edit edits one or more input images.
func (i *OpenAIImages) Edit(ctx context.Context, req OpenAIImageRequest) (map[string]any, error) {
	body := req.toBody()
	if req.Model == "" {
		delete(body, "model")
	}
	return i.t.do(ctx, requestOpts{Method: "POST", Path: "/openai/images/edits", Body: body})
}

// OpenAIImageFile contains an image or mask to upload.
type OpenAIImageFile struct {
	Filename string
	Data     []byte
}

func (f OpenAIImageFile) writePart(form *multipart.Writer, name string) error {
	headers := make(textproto.MIMEHeader)
	headers.Set("Content-Disposition", mime.FormatMediaType("form-data", map[string]string{
		"name": name, "filename": f.Filename,
	}))
	headers.Set("Content-Type", http.DetectContentType(f.Data))
	part, err := form.CreatePart(headers)
	if err != nil {
		return err
	}
	_, err = part.Write(f.Data)
	return err
}

// EditMultipart edits local image files. Pass non-file options such as prompt and model in fields.
func (i *OpenAIImages) EditMultipart(ctx context.Context, fields map[string]string, images []OpenAIImageFile, mask *OpenAIImageFile) (map[string]any, error) {
	if len(images) == 0 {
		return nil, errors.New("at least one image file is required")
	}
	var body bytes.Buffer
	form := multipart.NewWriter(&body)
	for name, value := range fields {
		if err := form.WriteField(name, value); err != nil {
			return nil, err
		}
	}
	for _, image := range images {
		if err := image.writePart(form, "image"); err != nil {
			return nil, err
		}
	}
	if mask != nil {
		if err := mask.writePart(form, "mask"); err != nil {
			return nil, err
		}
	}
	if err := form.Close(); err != nil {
		return nil, err
	}
	return i.t.do(ctx, requestOpts{
		Method:       "POST",
		Path:         "/openai/images/edits",
		RawBody:      body.Bytes(),
		ExtraHeaders: map[string]string{"Content-Type": form.FormDataContentType()},
	})
}

// OpenAIChat exposes “/v1/chat/completions“.
type OpenAIChat struct{ t *transport }

// Completions returns the completions sub-namespace.
func (c *OpenAIChat) Completions() *OpenAIChatCompletions { return &OpenAIChatCompletions{t: c.t} }

// OpenAIChatCompletions exposes chat.completions.create.
type OpenAIChatCompletions struct{ t *transport }

// Create performs a blocking (non-streaming) chat completion.
func (c *OpenAIChatCompletions) Create(ctx context.Context, req ChatCompletionRequest) (map[string]any, error) {
	body := req.toBody()
	delete(body, "stream")
	return c.t.do(ctx, requestOpts{Method: "POST", Path: "/v1/chat/completions", Body: body})
}

// CreateStream performs a streaming chat completion and returns a
// channel of decoded chunks (each a “map[string]any“ parsed from a
// single SSE “data:“ line).
func (c *OpenAIChatCompletions) CreateStream(ctx context.Context, req ChatCompletionRequest) (<-chan map[string]any, <-chan error) {
	req.Stream = true
	return streamDecode(c.t, "/v1/chat/completions", req.toBody())
}

// OpenAIResponses exposes the configured OpenAI-compatible Responses endpoint.
type OpenAIResponses struct {
	t    *transport
	path string
}

// Create performs a blocking responses.create.
func (r *OpenAIResponses) Create(ctx context.Context, req ResponsesRequest) (map[string]any, error) {
	body := req.toBody()
	delete(body, "stream")
	return r.t.do(ctx, requestOpts{Method: "POST", Path: r.path, Body: body})
}

// CreateStream performs a streaming responses.create.
func (r *OpenAIResponses) CreateStream(ctx context.Context, req ResponsesRequest) (<-chan map[string]any, <-chan error) {
	req.Stream = true
	return streamDecode(r.t, r.path, req.toBody())
}

// streamDecode wraps transport.stream and parses each SSE data line as JSON.
func streamDecode(t *transport, path string, body any) (<-chan map[string]any, <-chan error) {
	raw, rawErr := t.stream(context.Background(), path, body)
	out := make(chan map[string]any)
	errCh := make(chan error, 1)
	go func() {
		defer close(out)
		defer close(errCh)
		for {
			select {
			case chunk, ok := <-raw:
				if !ok {
					return
				}
				parsed := map[string]any{}
				if err := json.Unmarshal(chunk, &parsed); err == nil {
					out <- parsed
				}
			case err, ok := <-rawErr:
				if ok && err != nil {
					errCh <- err
					return
				}
				if !ok {
					return
				}
			}
		}
	}()
	return out, errCh
}
