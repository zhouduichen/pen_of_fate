import { Routes, Route } from 'react-router-dom'
import AppLayout from './components/AppLayout'
import ProjectList from './pages/ProjectList'
import ImportAnalysis from './pages/ImportAnalysis'
import CoreConfirm from './pages/CoreConfirm'
import AssetProcessing from './pages/AssetProcessing'
import PlaytestEdit from './pages/PlaytestEdit'
import ExportPublish from './pages/ExportPublish'
import Settings from './pages/Settings'

export default function App() {
  return (
    <Routes>
      <Route path="/" element={<ProjectList />} />
      <Route element={<AppLayout />}>
        <Route path="/step/import" element={<ImportAnalysis />} />
        <Route path="/step/confirm" element={<CoreConfirm />} />
        <Route path="/step/assets" element={<AssetProcessing />} />
        <Route path="/step/playtest" element={<PlaytestEdit />} />
        <Route path="/step/export" element={<ExportPublish />} />
        <Route path="/settings" element={<Settings />} />
      </Route>
    </Routes>
  )
}
