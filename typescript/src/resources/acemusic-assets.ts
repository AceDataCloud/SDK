/** Metadata returned by ACE Music asset lookups. */
export interface AcemusicAsset {
  id: string;
  type: 'midi' | 'image' | 'video';
  name: string;
  status: 'available' | 'expired';
  expires_at?: number;
  duration_seconds?: number;
}

export interface AcemusicAssetResult extends Record<string, unknown> {
  success: boolean;
  data: AcemusicAsset;
}

export interface AcemusicAssetList extends Record<string, unknown> {
  items: AcemusicAsset[];
  count: number;
}
