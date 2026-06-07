export interface Project {
  id: string
  name: string
  description: string
  status: string
  current_stage: string
  created_at: string
  updated_at: string
}

export interface Candidate {
  id: string
  candidate_type: string
  entity_id: string
  payload_json: any
  confidence: number
  summary: string
  status: string
  created_at: string
}

export interface ActiveRef {
  version_id: string
  version_number: number
  content: any
  created_at: string
}

export interface GameScriptNode {
  id: string
  chapter_id: string
  scene_id: string
  background_ref: string
  bgm_ref: string
  lines: GameScriptLine[]
  choices: GameScriptChoice[]
}

export interface GameScriptLine {
  id: string
  character_id: string
  text: string
  emotion: string
  expression?: string
}

export interface GameScriptChoice {
  id: string
  text: string
  target_node_id: string
}

export interface Asset {
  id: string
  asset_type: string
  owner_type: string
  owner_id: string
  file_path: string
  thumbnail_path: string
  file_url?: string
  thumbnail_url?: string
  source: string
  status: string
  created_at: string
}

export interface Snapshot {
  id: string
  name: string
  stage: string
  created_reason: string
  created_at: string
}

export interface AIConfig {
  id: string
  project_id: string
  provider: string
  api_base: string
  model_name: string
  is_active: string
  created_at: string
}
