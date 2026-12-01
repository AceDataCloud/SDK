package acedatacloud

import (
	"context"
	"net/url"
)

// GeminiGenerateContentRequest contains native Gemini JSON fields. Model selects the URL path.
type GeminiGenerateContentRequest struct {
	Model             string
	Contents          []map[string]any
	GenerationConfig  map[string]any
	SystemInstruction map[string]any
	SafetySettings    []map[string]any
	Tools             []map[string]any
	ToolConfig        map[string]any
	Extra             map[string]any
}

func (r GeminiGenerateContentRequest) body() map[string]any {
	body := map[string]any{"contents": r.Contents}
	if r.GenerationConfig != nil {
		body["generationConfig"] = r.GenerationConfig
	}
	if r.SystemInstruction != nil {
		body["systemInstruction"] = r.SystemInstruction
	}
	if r.SafetySettings != nil {
		body["safetySettings"] = r.SafetySettings
	}
	if r.Tools != nil {
		body["tools"] = r.Tools
	}
	if r.ToolConfig != nil {
		body["toolConfig"] = r.ToolConfig
	}
	for key, value := range r.Extra {
		if _, present := body[key]; !present && key != "model" {
			body[key] = value
		}
	}
	return body
}

// Gemini exposes the native Gemini API.
type Gemini struct{ t *transport }

// Gemini returns the native Gemini resource.
func (c *Client) Gemini() *Gemini { return &Gemini{t: c.transport} }

// GenerateContent sends a native JSON request and returns the Gemini response.
func (g *Gemini) GenerateContent(ctx context.Context, req GeminiGenerateContentRequest) (map[string]any, error) {
	path := "/v1/models/" + url.PathEscape(req.Model) + ":generateContent"
	return g.t.do(ctx, requestOpts{Method: "POST", Path: path, Body: req.body()})
}

// StreamGenerateContent yields native Gemini objects from the SSE stream.
func (g *Gemini) StreamGenerateContent(ctx context.Context, req GeminiGenerateContentRequest) (<-chan map[string]any, <-chan error) {
	path := "/v1/models/" + url.PathEscape(req.Model) + ":streamGenerateContent?alt=sse"
	return g.t.streamJSON(ctx, path, req.body())
}
