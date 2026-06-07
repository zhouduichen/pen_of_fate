import { create } from 'zustand'

interface ProjectStore {
  currentProjectId: string | null
  currentStep: number
  setCurrentProject: (id: string) => void
  setCurrentStep: (step: number) => void
}

export const useProjectStore = create<ProjectStore>((set) => ({
  currentProjectId: 'demo-project-001',
  currentStep: 0,
  setCurrentProject: (id) => set({ currentProjectId: id }),
  setCurrentStep: (step) => set({ currentStep: step }),
}))
