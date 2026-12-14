package acedatacloud

import "testing"

func TestMagiOptionalGenerationSettings(t *testing.T) {
	if _, ok := (MagiGenerateRequest{}).toBody()["generate_audio"]; ok {
		t.Fatal("omitted audio must use the service default")
	}
	silent, seed := false, 0
	body := (MagiGenerateRequest{GenerateAudio: &silent, Seed: &seed}).toBody()
	if body["generate_audio"] != false || body["seed"] != 0 || body["async"] != true {
		t.Fatalf("incorrect payload: %#v", body)
	}
}
