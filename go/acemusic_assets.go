package acedatacloud

import "encoding/json"

// AcemusicAsset describes one caller-owned MIDI, image, or video reference.
type AcemusicAsset struct {
	ID              string   `json:"id"`
	Type            string   `json:"type"`
	Name            string   `json:"name"`
	Status          string   `json:"status"`
	ExpiresAt       *float64 `json:"expires_at,omitempty"`
	DurationSeconds *float64 `json:"duration_seconds,omitempty"`
}

// AcemusicAssetResult is the synchronous result of querying one asset.
type AcemusicAssetResult struct {
	Success bool          `json:"success"`
	Data    AcemusicAsset `json:"data"`
}

// AcemusicAssetList contains a page of assets and the matching total.
type AcemusicAssetList struct {
	Items []AcemusicAsset `json:"items"`
	Count int             `json:"count"`
}

func decodeAcemusicAssetResponse[T AcemusicAssetResult | AcemusicAssetList](data map[string]any, err error) (*T, error) {
	if err != nil {
		return nil, err
	}
	raw, err := json.Marshal(data)
	if err != nil {
		return nil, err
	}
	var out T
	if err := json.Unmarshal(raw, &out); err != nil {
		return nil, err
	}
	return &out, nil
}
