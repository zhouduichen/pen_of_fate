import api from './client'
import type {
  Project, Candidate, ActiveRef, Asset, Snapshot, AIConfig,
  VoiceModelStatus, VoiceProfile, ComfyUIStatus, ComfyUILoraProfile, GenerationJob,
} from '../types'

// Projects
export const listProjects = () => api.get<Project[]>('/projects').then(r => r.data)

export const getProject = (id: string) => api.get<Project>(`/projects/${id}`).then(r => r.data)

export const createProject = (name: string, description = '') =>
  api.post('/projects', { name, description }).then(r => r.data)

// Source
export const importSource = (projectId: string, text: string, title = '') =>
  api.post(`/projects/${projectId}/source`, { text, title }).then(r => r.data)

export const getSourceDocuments = (projectId: string) =>
  api.get(`/projects/${projectId}/source`).then(r => r.data)

// Candidates
export const listCandidates = (projectId: string, type?: string) =>
  api.get<Candidate[]>(`/projects/${projectId}/candidates`, { params: { candidate_type: type } }).then(r => r.data)

export const acceptCandidate = (projectId: string, candidateId: string) =>
  api.post(`/projects/${projectId}/candidates/${candidateId}/accept`).then(r => r.data)

export const rejectCandidate = (projectId: string, candidateId: string) =>
  api.post(`/projects/${projectId}/candidates/${candidateId}/reject`).then(r => r.data)

export const getActiveRefs = (projectId: string) =>
  api.get<Record<string, ActiveRef>>(`/projects/${projectId}/candidates/active-refs`).then(r => r.data)

export const generateGameScript = (projectId: string) =>
  api.post(`/projects/${projectId}/candidates/generate-gamescript`).then(r => r.data)

// GameScript
export const getGameScript = (projectId: string) =>
  api.get(`/projects/${projectId}/gamescript`).then(r => r.data)

export const updateGameScriptNode = (projectId: string, nodeId: string, patch: any) =>
  api.patch(`/projects/${projectId}/gamescript/nodes/${nodeId}`, patch).then(r => r.data)

export const validateGameScript = (projectId: string) =>
  api.get(`/projects/${projectId}/gamescript/validate`).then(r => r.data)

// Assets
export const listAssets = (projectId: string, type?: string) =>
  api.get<Asset[]>(`/projects/${projectId}/assets`, { params: { asset_type: type } }).then(r => r.data)

export const uploadAsset = (
  projectId: string, file: File, assetType: string, ownerType = '', ownerId = '',
) => {
  const fd = new FormData()
  fd.append('file', file)
  fd.append('asset_type', assetType)
  fd.append('owner_type', ownerType)
  fd.append('owner_id', ownerId)
  return api.post(`/projects/${projectId}/assets/upload`, fd, {
    headers: { 'Content-Type': 'multipart/form-data' },
  }).then(r => r.data)
}

export const deleteAsset = (projectId: string, assetId: string) =>
  api.delete(`/projects/${projectId}/assets/${assetId}`).then(r => r.data)

export const getAssetUsages = (projectId: string, assetId: string) =>
  api.get(`/projects/${projectId}/assets/${assetId}/usages`).then(r => r.data)

// ComfyUI
export const getComfyUIStatus = (projectId: string) =>
  api.get<ComfyUIStatus>(`/projects/${projectId}/comfyui/status`).then(r => r.data)

export const retryComfyUI = (projectId: string) =>
  api.post<{ result: string; server: { connected: boolean; error?: string } }>(`/projects/${projectId}/comfyui/retry`).then(r => r.data)

export const generateComfyUIImage = (
  projectId: string,
  payload: {
    reference_asset_id: string
    character_id?: string
    outfit_request?: string
    extra_prompt?: string
    negative_prompt?: string
    asset_type?: string
    owner_type?: string
    owner_id?: string
    lora_name?: string
  },
) => api.post<{ job: GenerationJob; asset: Asset }>(`/projects/${projectId}/comfyui/generate-image`, payload).then(r => r.data)

export const trainComfyUILora = (
  projectId: string,
  payload: {
    reference_asset_id: string
    character_id?: string
    trigger_word?: string
    lora_name?: string
  },
) => api.post<{ job: GenerationJob; profile: ComfyUILoraProfile; reference_asset: Asset }>(`/projects/${projectId}/comfyui/train-lora`, payload).then(r => r.data)

// Voice
export const getVoiceStatus = (projectId: string) =>
  api.get<VoiceModelStatus>(`/projects/${projectId}/voice/status`).then(r => r.data)

export const listVoiceProfiles = (projectId: string) =>
  api.get<VoiceProfile[]>(`/projects/${projectId}/voice/profiles`).then(r => r.data)

export const generateVoice = (
  projectId: string,
  payload: { character_id: string; text?: string; voice_requirement?: string; cfg_value?: number; inference_timesteps?: number },
) => api.post(`/projects/${projectId}/voice/generate`, payload, { timeout: 600000 }).then(r => r.data)

// Snapshots
export const createSnapshot = (projectId: string, name = '') =>
  api.post(`/projects/${projectId}/snapshots`, { name }).then(r => r.data)

export const listSnapshots = (projectId: string) =>
  api.get<Snapshot[]>(`/projects/${projectId}/snapshots`).then(r => r.data)

export const restoreSnapshot = (projectId: string, snapshotId: string) =>
  api.post(`/projects/${projectId}/snapshots/${snapshotId}/restore`).then(r => r.data)

// Export
export const exportWeb = (projectId: string) =>
  api.post(`/projects/${projectId}/export/web`).then(r => r.data)

export const exportRenPy = (projectId: string) =>
  api.post(`/projects/${projectId}/export/renpy`).then(r => r.data)

// AI Config
export const getAIConfigs = (projectId: string) =>
  api.get<AIConfig[]>(`/projects/${projectId}/aiconfig`).then(r => r.data)

export const createAIConfig = (projectId: string, config: { provider: string; api_key: string; api_base?: string; model_name?: string }) =>
  api.post(`/projects/${projectId}/aiconfig`, config).then(r => r.data)

export const updateAIConfig = (projectId: string, configId: string, patch: Partial<{ provider: string; api_key: string; api_base: string; model_name: string; is_active: string }>) =>
  api.patch(`/projects/${projectId}/aiconfig/${configId}`, patch).then(r => r.data)

export const deleteAIConfig = (projectId: string, configId: string) =>
  api.delete(`/projects/${projectId}/aiconfig/${configId}`).then(r => r.data)
