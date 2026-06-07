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
  metadata_json?: Record<string, any>
  created_at: string
}

export interface GenerationJob {
  id: string
  job_type: string
  status: string
  progress: number
  input_json: any
  output_json: any
  error_message: string
  created_at: string
  started_at?: string | null
  finished_at?: string | null
}

export interface ComfyUIStatus {
  project_id: string
  base_url: string
  root_dir: string
  root_exists: boolean
  workflow_path: string
  workflow_exists: boolean
  lora_dir: string
  lora_dir_exists: boolean
  server: {
    connected: boolean
    error?: string
    prompt?: any
  }
  auto_start?: {
    attempted: boolean
    running: boolean
  }
}

export interface ComfyUILoraProfile {
  mode: string
  reference_asset_id: string
  character_id: string
  trigger_word: string
  lora_name: string
  workflow_path: string
  message?: string
  lora_file?: string
  comfyui_prompt_id?: string
}

export interface VoiceProfile {
  id: string
  name?: string
  role?: string
  speaking_style?: string
  voice_suggestion?: string
}

export interface VoiceModelStatus {
  status: 'ready' | 'incomplete'
  runtime_ready: boolean
  model_dir: string
  repo_dir: string
  missing_files: string[]
  undersized_files: Array<{ name: string; size: number; minimum: number }>
  module_available: boolean
  soundfile_available: boolean
  warnings: string[]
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
