package acedatacloud

import "context"

// WebExtratorContentType identifies the expected kind of extracted content.
type WebExtratorContentType string

const (
	WebExtratorContentProduct WebExtratorContentType = "product"
	WebExtratorContentArticle WebExtratorContentType = "article"
	WebExtratorContentGeneral WebExtratorContentType = "general"
)

// WebExtratorWaitUntil selects the navigation milestone to wait for.
type WebExtratorWaitUntil string

const (
	WebExtratorWaitLoad             WebExtratorWaitUntil = "load"
	WebExtratorWaitDOMContentLoaded WebExtratorWaitUntil = "domcontentloaded"
	WebExtratorWaitNetworkIdle      WebExtratorWaitUntil = "networkidle"
	WebExtratorWaitCommit           WebExtratorWaitUntil = "commit"
)

// WebExtratorResourceType is a browser resource category that may be blocked.
type WebExtratorResourceType string

const (
	WebExtratorResourceImage      WebExtratorResourceType = "image"
	WebExtratorResourceFont       WebExtratorResourceType = "font"
	WebExtratorResourceMedia      WebExtratorResourceType = "media"
	WebExtratorResourceStylesheet WebExtratorResourceType = "stylesheet"
	WebExtratorResourceXHR        WebExtratorResourceType = "xhr"
	WebExtratorResourceFetch      WebExtratorResourceType = "fetch"
)

// WebExtratorSameSite is a browser cookie's same-site setting.
type WebExtratorSameSite string

const (
	WebExtratorSameSiteStrict WebExtratorSameSite = "Strict"
	WebExtratorSameSiteLax    WebExtratorSameSite = "Lax"
	WebExtratorSameSiteNone   WebExtratorSameSite = "None"
)

// WebExtratorCookie is a cookie for the requested page. Name, Value and Domain
// are required by the API.
type WebExtratorCookie struct {
	Name     string              `json:"name"`
	Value    string              `json:"value"`
	Domain   string              `json:"domain"`
	Path     string              `json:"path,omitempty"`
	Expires  *float64            `json:"expires,omitempty"`
	HTTPOnly *bool               `json:"httpOnly,omitempty"`
	Secure   *bool               `json:"secure,omitempty"`
	SameSite WebExtratorSameSite `json:"sameSite,omitempty"`
}

// WebExtratorOptions contains optional navigation and request settings shared
// by extraction and rendering. Omitted values use the server's defaults.
type WebExtratorOptions struct {
	WaitUntil       WebExtratorWaitUntil `json:"wait_until,omitempty"`
	Timeout         *int                 `json:"timeout,omitempty"` // Seconds.
	Delay           *int                 `json:"delay,omitempty"`   // Seconds.
	WaitForSelector string               `json:"wait_for_selector,omitempty"`
	// Use a pointer to an empty slice to disable the default resource blocking.
	BlockResources  *[]WebExtratorResourceType `json:"block_resources,omitempty"`
	Headers         map[string]string          `json:"headers,omitempty"`
	UserAgent       string                     `json:"user_agent,omitempty"`
	Cookies         []WebExtratorCookie        `json:"cookies,omitempty"`
	CallbackURL     string                     `json:"callback_url,omitempty"`
	Async           *bool                      `json:"async,omitempty"`
	BypassCache     *bool                      `json:"bypass_cache,omitempty"`
	CacheTTLSeconds *int                       `json:"cache_ttl_seconds,omitempty"`
}

// WebExtratorExtractRequest holds the inputs for structured page extraction.
type WebExtratorExtractRequest struct {
	URL          string                 `json:"url"`
	ExpectedType WebExtratorContentType `json:"expected_type,omitempty"`
	EnableLLM    *bool                  `json:"enable_llm,omitempty"`
	WebExtratorOptions
}

// WebExtratorRenderRequest holds the inputs for browser rendering.
type WebExtratorRenderRequest struct {
	URL string `json:"url"`
	WebExtratorOptions
}

// WebExtrator exposes the provider's page extraction and rendering operations.
type WebExtrator struct{ t *transport }

// WebExtrator returns the provider-specific WebExtrator client.
func (c *Client) WebExtrator() *WebExtrator { return &WebExtrator{t: c.transport} }

// Extract submits a page extraction request. Wait returns the extraction result
// immediately when the server responds synchronously.
func (w *WebExtrator) Extract(ctx context.Context, req WebExtratorExtractRequest) (*TaskHandle, error) {
	return w.submit(ctx, req.URL, "/webextrator/extract", req)
}

// Render submits a page rendering request. Wait returns the rendered page
// immediately when the server responds synchronously.
func (w *WebExtrator) Render(ctx context.Context, req WebExtratorRenderRequest) (*TaskHandle, error) {
	return w.submit(ctx, req.URL, "/webextrator/render", req)
}

func (w *WebExtrator) submit(ctx context.Context, url, path string, body any) (*TaskHandle, error) {
	if url == "" {
		return nil, &ValidationError{&APIError{Message: "WebExtrator URL is required", ErrCode: "bad_request"}}
	}
	result, err := w.t.do(ctx, requestOpts{Method: "POST", Path: path, Body: body})
	if err != nil {
		return nil, err
	}
	// Completed web responses can contain text or structured data without
	// any artifact URL. The public synchronous response carries finished_at.
	handle := newTaskHandle(taskIDFrom(result), endpointFor("webextrator"), w.t, result)
	if result["finished_at"] != nil {
		handle.last = map[string]any{"response": result}
		handle.done = true
	}
	return handle, nil
}
