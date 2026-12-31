package acedatacloud_test

import (
	"context"
	"net/http"
	"testing"

	sdk "github.com/AceDataCloud/SDK/go"
)

func TestVideoRequiresActiveProvider(t *testing.T) {
	client := publicContractClient(t, func(w http.ResponseWriter, r *http.Request) {
		t.Error("unexpected network request")
	})
	for _, name := range []string{"", "pika", "pixverse", "sora", "kickart", "digital-human"} {
		_, _, err := client.Video().Generate(context.Background(), sdk.VideoGenerateRequest{Provider: name, Prompt: "sample"})
		if err == nil || err.Error() != "specify an active video provider" {
			t.Errorf("provider %q: %v", name, err)
		}
	}
}
