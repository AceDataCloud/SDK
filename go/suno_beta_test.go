package acedatacloud

import (
	"context"
	"encoding/json"
	"errors"
	"fmt"
	"io"
	"net/http"
	"reflect"
	"strings"
	"testing"
)

type sunoBetaRoundTrip func(*http.Request) (*http.Response, error)

func (roundTrip sunoBetaRoundTrip) RoundTrip(req *http.Request) (*http.Response, error) {
	return roundTrip(req)
}

func TestSunoBetaContract(t *testing.T) {
	const (
		base     = "https://example.test"
		models   = "/suno/custom-models"
		projects = "/suno/projects"
		model    = "model-fixture"
		project  = "project-fixture"
		revision = "revision-fixture"
	)
	ctx := context.Background()
	clips := []string{base + "/clip-0.mp3", base + "/clip-1.mp3", base + "/clip-2.mp3", base + "/clip-3.mp3", base + "/clip-4.mp3", base + "/clip-5.mp3"}
	trueValue, falseValue, zeroInt, zeroFloat := true, false, 0, 0.0
	saved := `{"success":true,"data":{"id":"project-fixture","version_id":"saved-revision"}}`
	initial := `{"success":true,"data":{"id":"project-fixture","version_id":"revision-fixture"}}`

	cases := []struct {
		path, action, body, result, taskID string
		call                               func(*Suno, string) (any, error)
	}{
		{models, "create", `{"action":"create","name":"Fixture","audio_urls":["https://example.test/clip-0.mp3","https://example.test/clip-1.mp3","https://example.test/clip-2.mp3","https://example.test/clip-3.mp3","https://example.test/clip-4.mp3","https://example.test/clip-5.mp3"]}`,
			`{"success":true,"id":"model-fixture","task_id":"training-fixture","status":"queued"}`, "", func(suno *Suno, key string) (any, error) {
				return suno.CreateCustomModel(ctx, SunoCreateCustomModelRequest{Name: "Fixture", AudioURLs: clips, IdempotencyKey: key})
			}},
		{models, "generate", `{"action":"generate","id":"model-fixture","instrumental":false,"lyric":"Fixture verse","async":true}`,
			`{"success":true,"data":[{"id":"audio-fixture"}]}`, "song-task", func(suno *Suno, _ string) (any, error) {
				return suno.GenerateWithCustomModel(ctx, SunoGenerateWithCustomModelRequest{
					ID: model, Instrumental: &falseValue, Lyric: "Fixture verse", Async: &trueValue,
				})
			}},
		{models, "retrieve", `{"action":"retrieve","id":"model-fixture"}`,
			`{"success":true,"data":{"id":"model-fixture"}}`, "", func(suno *Suno, _ string) (any, error) {
				return suno.GetCustomModel(ctx, SunoGetCustomModelRequest{ID: model})
			}},
		{models, "retrieve_batch", `{"action":"retrieve_batch","offset":0}`,
			`{"success":true,"data":{"items":[{"id":"model-fixture"}],"count":1}}`, "", func(suno *Suno, _ string) (any, error) {
				return suno.ListCustomModels(ctx, SunoListCustomModelsRequest{Offset: &zeroInt})
			}},
		{models, "delete", `{"action":"delete","id":"model-fixture"}`,
			`{"success":true,"data":{"id":"model-fixture","status":"archived","capacity_released":false}}`, "", func(suno *Suno, _ string) (any, error) {
				return suno.ArchiveCustomModel(ctx, SunoArchiveCustomModelRequest{ID: model})
			}},
		{projects, "create", `{"action":"create","title":"Fixture"}`, initial, "", func(suno *Suno, key string) (any, error) {
			return suno.CreateProject(ctx, SunoCreateProjectRequest{Title: "Fixture", IdempotencyKey: key})
		}},
		{projects, "retrieve", `{"action":"retrieve","id":"project-fixture"}`, initial, "", func(suno *Suno, _ string) (any, error) {
			return suno.GetProject(ctx, SunoGetProjectRequest{ID: project})
		}},
		{projects, "save", `{"action":"save","id":"project-fixture","version_id":"revision-fixture","state":{"tracks":[],"timing":{"bps":2}}}`,
			`{"success":true,"task_id":"save-receipt","data":{"id":"project-fixture","version_id":"saved-revision"}}`, "", func(suno *Suno, key string) (any, error) {
				return suno.SaveProject(ctx, SunoSaveProjectRequest{
					ID: project, VersionID: revision, IdempotencyKey: key,
					State: map[string]any{"tracks": []any{}, "timing": map[string]any{"bps": 2}},
				})
			}},
		{projects, "upload", `{"action":"upload","id":"project-fixture","version_id":"revision-fixture","audio_url":"https://example.test/source.mp3","async":true}`,
			`{"success":true,"data":{"id":"project-fixture","candidate":{"id":"uploaded-fixture"}}}`, "upload-task", func(suno *Suno, key string) (any, error) {
				return suno.UploadProjectAudio(ctx, SunoUploadProjectAudioRequest{
					ID: project, VersionID: revision, AudioURL: base + "/source.mp3", IdempotencyKey: key,
				})
			}},
		{projects, "add_track", `{"action":"add_track","id":"project-fixture","version_id":"revision-fixture","audio_id":"audio-fixture","gain":0,"async":false}`,
			saved, "add-task", func(suno *Suno, key string) (any, error) {
				return suno.AddProjectTrack(ctx, SunoAddProjectTrackRequest{
					ID: project, VersionID: revision, AudioID: "audio-fixture", Gain: &zeroFloat, Async: &falseValue, IdempotencyKey: key,
				})
			}},
		{projects, "generate_track", `{"action":"generate_track","id":"project-fixture","version_id":"revision-fixture","source_audio_id":"source-fixture","render_audio_id":"render-fixture","stem_control_tags":"drums","model":"chirp-v6","start_seconds":0,"end_seconds":5,"instrumental":false,"async":true}`,
			`{"success":true,"data":{"id":"project-fixture","candidates":[{"id":"generated-fixture"}]}}`, "generation-task", func(suno *Suno, key string) (any, error) {
				return suno.GenerateProjectTrack(ctx, SunoGenerateProjectTrackRequest{
					ID: project, VersionID: revision, SourceAudioID: "source-fixture", RenderAudioID: "render-fixture",
					StemControlTags: "drums", Model: "chirp-v6", StartSeconds: 0, EndSeconds: 5, Instrumental: &falseValue, IdempotencyKey: key,
				})
			}},
		{projects, "replace_section", `{"action":"replace_section","id":"project-fixture","version_id":"revision-fixture","source_audio_id":"source-fixture","model":"chirp-v6","start_seconds":0,"end_seconds":5,"fixed":false,"async":true}`,
			`{"success":true,"data":{"id":"project-fixture","candidates":[{"id":"replacement-fixture"}]}}`, "replacement-task", func(suno *Suno, key string) (any, error) {
				return suno.ReplaceProjectSection(ctx, SunoReplaceProjectSectionRequest{
					ID: project, VersionID: revision, SourceAudioID: "source-fixture", Model: "chirp-v6",
					StartSeconds: 0, EndSeconds: 5, Fixed: &falseValue, IdempotencyKey: key,
				})
			}},
		{projects, "commit_candidate", `{"action":"commit_candidate","id":"project-fixture","version_id":"revision-fixture","operation_id":"origin-operation","candidate_id":"candidate-fixture","track_id":"track-fixture","async":true}`,
			saved, "commit-task", func(suno *Suno, key string) (any, error) {
				return suno.CommitProjectCandidate(ctx, SunoCommitProjectCandidateRequest{
					ID: project, VersionID: revision, OperationID: "origin-operation",
					CandidateID: "candidate-fixture", TrackID: "track-fixture", IdempotencyKey: key,
				})
			}},
		{projects, "remove_track", `{"action":"remove_track","id":"project-fixture","version_id":"revision-fixture","track_id":"track-fixture"}`,
			`{"success":true,"task_id":"remove-receipt","data":{"id":"project-fixture","removed_track_id":"track-fixture","version_id":"saved-revision"}}`, "", func(suno *Suno, key string) (any, error) {
				return suno.RemoveProjectTrack(ctx, SunoRemoveProjectTrackRequest{
					ID: project, VersionID: revision, TrackID: "track-fixture", IdempotencyKey: key,
				})
			}},
		{projects, "render", `{"action":"render","id":"project-fixture","version_id":"revision-fixture","title":"Fixture","start_beats":0,"async":true}`,
			`{"success":true,"data":{"id":"project-fixture","audio_url":"https://example.test/render.mp3"}}`, "render-task", func(suno *Suno, key string) (any, error) {
				return suno.RenderProject(ctx, SunoRenderProjectRequest{
					ID: project, VersionID: revision, Title: "Fixture", StartBeats: &zeroFloat, IdempotencyKey: key,
				})
			}},
	}

	for _, test := range cases {
		t.Run(strings.TrimPrefix(test.path, "/suno/")+"/"+test.action, func(t *testing.T) {
			projectWrite := test.path == projects && test.action != "retrieve"
			key := ""
			if projectWrite || test.path == models && test.action == "create" {
				key = "caller-" + test.action
			}
			status, code := http.StatusBadRequest, "bad_request"
			errorKey := key
			if projectWrite {
				status, code = http.StatusConflict, "idempotency_key_conflict"
				errorKey = "conflicting-" + test.action
			}

			type exchange struct {
				path, body, key, response string
				status                    int
			}
			exchanges := []exchange{{test.path, test.body, key, test.result, http.StatusOK}}
			terminal := ""
			if test.taskID != "" {
				exchanges[0].response = fmt.Sprintf(`{"task_id":%q,"trace_id":"acceptance-trace"}`, test.taskID)
				terminal = fmt.Sprintf(`{"id":%q,"finished_at":10,"response":%s}`, test.taskID, test.result)
				exchanges = append(exchanges, exchange{
					"/suno/tasks", fmt.Sprintf(`{"action":"retrieve","id":%q}`, test.taskID), "", terminal, http.StatusOK,
				})
			}
			rejected := fmt.Sprintf(`{"error":{"code":%q,"message":"Fixture rejected"},"trace_id":"error-trace"}`, code)
			exchanges = append(exchanges, exchange{test.path, test.body, errorKey, rejected, status})

			calls := 0
			transport := sunoBetaRoundTrip(func(req *http.Request) (*http.Response, error) {
				if calls >= len(exchanges) {
					t.Fatalf("unexpected request %s %s", req.Method, req.URL)
				}
				want := exchanges[calls]
				calls++
				if req.Method != http.MethodPost || req.URL.String() != base+want.path {
					t.Fatalf("request %d was %s %s, expected POST %s%s", calls, req.Method, req.URL, base, want.path)
				}
				if req.Header.Get("Authorization") != "Bearer fixture" || req.Header.Get("Idempotency-Key") != want.key {
					t.Fatalf("request %d used incorrect authentication or idempotency header", calls)
				}
				defer req.Body.Close()
				var actual any
				if err := json.NewDecoder(req.Body).Decode(&actual); err != nil {
					t.Fatal(err)
				}
				assertSunoBetaJSON(t, actual, want.body)
				return &http.Response{
					StatusCode: want.status, Header: http.Header{"Content-Type": {"application/json"}},
					Body: io.NopCloser(strings.NewReader(want.response)),
				}, nil
			})
			client, err := NewClient(WithAPIToken("fixture"), WithBaseURL(base), WithHTTPClient(&http.Client{Transport: transport}))
			if err != nil {
				t.Fatal(err)
			}
			if projectWrite {
				var validation *ValidationError
				if _, err := test.call(client.Suno(), "  "); !errors.As(err, &validation) || !strings.Contains(err.Error(), "Idempotency-Key") || calls != 0 {
					t.Fatalf("expected a local key validation error and zero requests, got %v, %d requests", err, calls)
				}
			}

			result, err := test.call(client.Suno(), key)
			if err != nil {
				t.Fatal(err)
			}
			if test.taskID == "" {
				assertSunoBetaJSON(t, result, test.result)
			} else {
				handle, ok := result.(*TaskHandle)
				if !ok || handle.ID != test.taskID {
					t.Fatalf("expected task handle for %s, got %#v", test.taskID, result)
				}
				completed, err := handle.Wait(ctx, 0, 0)
				if err != nil || !handle.Done() {
					t.Fatalf("task %s failed to reach terminal state: %v", handle.ID, err)
				}
				assertSunoBetaJSON(t, completed, terminal)
			}

			var apiErr Error
			if _, err := test.call(client.Suno(), errorKey); !errors.As(err, &apiErr) || apiErr.StatusCode() != status || apiErr.Code() != code || apiErr.TraceID() != "error-trace" {
				t.Fatalf("expected SDK error %d %s, got %v", status, code, err)
			}
			if calls != len(exchanges) {
				t.Fatalf("expected %d total requests, got %d", len(exchanges), calls)
			}
		})
	}
}

func TestSunoCustomGenerationWithOmittedAsyncIsTerminal(t *testing.T) {
	const base = "https://example.test"
	const submitted = `{"success":true,"task_id":"immediate-song","data":[{"id":"audio-fixture","audio_url":"https://example.test/song.mp3"}]}`
	calls := 0
	transport := sunoBetaRoundTrip(func(req *http.Request) (*http.Response, error) {
		calls++
		if req.Method != http.MethodPost || req.URL.String() != base+"/suno/custom-models" {
			t.Fatalf("unexpected request %s %s", req.Method, req.URL)
		}
		defer req.Body.Close()
		var actual any
		if err := json.NewDecoder(req.Body).Decode(&actual); err != nil {
			t.Fatal(err)
		}
		assertSunoBetaJSON(t, actual, `{"action":"generate","id":"model-fixture","instrumental":true}`)
		return &http.Response{StatusCode: http.StatusOK, Body: io.NopCloser(strings.NewReader(submitted))}, nil
	})
	client, err := NewClient(WithAPIToken("fixture"), WithBaseURL(base), WithHTTPClient(&http.Client{Transport: transport}))
	if err != nil {
		t.Fatal(err)
	}
	ctx := context.Background()
	instrumental := true
	handle, err := client.Suno().GenerateWithCustomModel(ctx, SunoGenerateWithCustomModelRequest{
		ID: "model-fixture", Instrumental: &instrumental,
	})
	if err != nil || handle == nil || handle.ID != "immediate-song" || !handle.Done() {
		t.Fatalf("expected completed original song handle, got %#v %v", handle, err)
	}
	completed, err := handle.Wait(ctx, 0, 0)
	if err != nil || calls != 1 {
		t.Fatalf("expected one request and no polling, got %d calls and %v", calls, err)
	}
	assertSunoBetaJSON(t, completed, `{"response":`+submitted+`}`)
}

func assertSunoBetaJSON(t *testing.T, actual any, rawExpected string) {
	t.Helper()
	var expected any
	if err := json.Unmarshal([]byte(rawExpected), &expected); err != nil {
		t.Fatal(err)
	}
	if !reflect.DeepEqual(actual, expected) {
		t.Fatalf("expected %s, got %#v", rawExpected, actual)
	}
}
