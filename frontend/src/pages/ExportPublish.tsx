import { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import {
  Card, Button, Typography, Row, Col, Tag, Space, message, Spin, List, Divider,
} from 'antd'
import {
  ExportOutlined, CheckCircleOutlined, FolderOpenOutlined, HistoryOutlined,
  ThunderboltOutlined,
} from '@ant-design/icons'
import { useProjectStore } from '../stores/projectStore'
import { exportWeb, createSnapshot, listSnapshots, validateGameScript, exportRenPy } from '../api'
import type { Snapshot } from '../types'

const { Title, Text } = Typography

export default function ExportPublish() {
  const navigate = useNavigate()
  const projectId = useProjectStore(s => s.currentProjectId)!
  const [exporting, setExporting] = useState(false)
  const [exportResult, setExportResult] = useState<any>(null)
  const [renpyExporting, setRenpyExporting] = useState(false)
  const [renpyResult, setRenpyResult] = useState<any>(null)
  const [snapshots, setSnapshots] = useState<Snapshot[]>([])
  const [validation, setValidation] = useState<any>(null)
  const [snapshotLoading, setSnapshotLoading] = useState(false)
  const [exportPath, setExportPath] = useState('')

  useEffect(() => {
    listSnapshots(projectId).then(setSnapshots).catch(() => {})
    validateGameScript(projectId).then(setValidation).catch(() => {})
  }, [projectId])

  const handleExport = async () => {
    setExporting(true)
    try {
      await createSnapshot(projectId, '导出前快照')
      const result = await exportWeb(projectId)
      setExportResult(result)
      setExportPath(result.export?.path || '')
      message.success('Web 包导出成功！')
    } catch (e: any) {
      message.error('导出失败：' + (e?.response?.data?.detail || e.message))
    } finally {
      setExporting(false)
    }
  }

  const handleRenPyExport = async () => {
    setRenpyExporting(true)
    try {
      await createSnapshot(projectId, 'Ren\'Py 导出前快照')
      const result = await exportRenPy(projectId)
      setRenpyResult(result)
      message.success('Ren\'Py 工程导出成功！')
    } catch (e: any) {
      message.error('Ren\'Py 导出失败：' + (e?.response?.data?.detail || e.message))
    } finally {
      setRenpyExporting(false)
    }
  }

  const handleSnapshot = async () => {
    setSnapshotLoading(true)
    try {
      await createSnapshot(projectId, '手动快照')
      message.success('快照已创建')
      const snaps = await listSnapshots(projectId)
      setSnapshots(snaps)
    } finally {
      setSnapshotLoading(false)
    }
  }

  const valid = validation?.valid ?? false

  return (
    <div style={{ maxWidth: 900, margin: '0 auto' }}>
      <Title level={3} className="page-title">第五步：导出发布</Title>
      <Text className="page-subtitle">
        项目已完成，导出可独立运行的包。
      </Text>

      <Row gutter={16}>
        <Col span={16}>
          {/* Web export */}
          <Card className="glass-card" style={{ marginBottom: 16 }}>
            <Space direction="vertical" style={{ width: '100%' }}>
              <Text strong style={{ fontSize: 16, color: '#4a3048' }}>
                <ExportOutlined style={{ marginRight: 8, color: '#f06292' }} />
                导出 Web 包
              </Text>
              <Text style={{ color: '#9e8a9b' }}>导出为可独立运行的 HTML/JS 包，可在浏览器中直接打开玩。</Text>

              {validation && (
                <div style={{ padding: '8px 12px', background: valid ? 'rgba(240, 98, 146, 0.04)' : 'rgba(255, 183, 77, 0.1)', borderRadius: 8 }}>
                  <Space>
                    <Tag color={valid ? 'pink' : 'gold'}>{valid ? '校验通过' : '存在警告'}</Tag>
                    {validation?.stats && (
                      <Text style={{ fontSize: 13, color: '#9e8a9b' }}>
                        {validation.stats.total_nodes} 个节点 · {validation.stats.total_lines} 条台词 ·
                        {validation.stats.total_choices} 个选项
                      </Text>
                    )}
                  </Space>
                  {!valid && validation?.errors?.length > 0 && (
                    <div style={{ marginTop: 4 }}>
                      {validation.errors.map((e: string, i: number) => (
                        <Text key={i} type="danger" style={{ fontSize: 12, display: 'block' }}>⚠ {e}</Text>
                      ))}
                    </div>
                  )}
                </div>
              )}

              <div style={{ marginTop: 8 }}>
                {exportResult ? (
                  <Space direction="vertical">
                    <Tag color="pink" style={{ padding: '4px 12px' }}>
                      <CheckCircleOutlined /> 导出成功
                    </Tag>
                    <Text style={{ color: '#4a3048' }}>导出路径：{exportPath}</Text>
                    <Text style={{ color: '#9e8a9b' }}>导出的 index.html 可在浏览器中直接运行。</Text>
                    <Button icon={<ExportOutlined />} onClick={handleExport} loading={exporting} className="pill-btn">
                      重新导出
                    </Button>
                  </Space>
                ) : (
                  <Button type="primary" size="large" onClick={handleExport} loading={exporting} icon={<ExportOutlined />} className="pill-btn">
                    {exporting ? '导出中...' : '导出 Web 包'}
                  </Button>
                )}
              </div>
            </Space>
          </Card>

          {/* Ren'Py export */}
          <Card className="glass-card" style={{ marginBottom: 16 }}>
            <Space direction="vertical" style={{ width: '100%' }}>
              <Text strong style={{ fontSize: 16, color: '#4a3048' }}>
                <FolderOpenOutlined style={{ marginRight: 8, color: '#f06292' }} />
                导出 Ren'Py 工程
              </Text>
              <Text style={{ color: '#9e8a9b' }}>导出为 Ren'Py 视觉小说工程，可使用 Ren'Py SDK 进一步编辑和打包。</Text>
              <div style={{ marginTop: 8 }}>
                {renpyResult ? (
                  <Space direction="vertical">
                    <Tag color="pink" style={{ padding: '4px 12px' }}>
                      <CheckCircleOutlined /> 导出成功
                    </Tag>
                    <Text style={{ color: '#4a3048' }}>导出路径：{renpyResult.export?.path}</Text>
                    <Text style={{ color: '#9e8a9b' }}>用 Ren'Py Launcher 打开 game 目录即可运行。</Text>
                    <Button icon={<FolderOpenOutlined />} onClick={handleRenPyExport} loading={renpyExporting} className="pill-btn">
                      重新导出
                    </Button>
                  </Space>
                ) : (
                  <Button size="large" onClick={handleRenPyExport} loading={renpyExporting} icon={<FolderOpenOutlined />} className="pill-btn">
                    {renpyExporting ? '导出中...' : '导出 Ren\'Py 工程'}
                  </Button>
                )}
              </div>
            </Space>
          </Card>

          {/* Content stats */}
          {validation?.stats && (
            <Card size="small" className="glass-card" title={<span style={{ color: '#4a3048' }}>内容统计</span>} style={{ marginBottom: 16 }}>
              <Row gutter={16}>
                <Col span={6}><Text strong style={{ color: '#f06292' }}>{validation.stats.total_nodes}</Text><Text style={{ color: '#9e8a9b' }}> 剧情节点</Text></Col>
                <Col span={6}><Text strong style={{ color: '#f06292' }}>{validation.stats.total_lines}</Text><Text style={{ color: '#9e8a9b' }}> 台词语句</Text></Col>
                <Col span={6}><Text strong style={{ color: '#f06292' }}>{validation.stats.total_choices}</Text><Text style={{ color: '#9e8a9b' }}> 选项</Text></Col>
                <Col span={6}><Text strong style={{ color: '#f06292' }}>{validation.stats.characters_referenced?.length || 0}</Text><Text style={{ color: '#9e8a9b' }}> 角色</Text></Col>
              </Row>
            </Card>
          )}

          {/* Tips */}
          <Card size="small" className="glass-card" title={<span style={{ color: '#4a3048' }}>后续扩展</span>}>
            <Text style={{ color: '#9e8a9b' }}>Ren'Py 工程导出已完成。后续将支持：</Text>
            <ul style={{ marginTop: 8, color: '#9e8a9b', fontSize: 13 }}>
              <li>Windows EXE 打包（一键安装包）</li>
              <li>分享链接（浏览器直接玩）</li>
              <li>移动端导出</li>
            </ul>
          </Card>
        </Col>

        <Col span={8}>
          {/* Snapshots */}
          <Card
            size="small"
            className="glass-card"
            title={<span style={{ color: '#4a3048' }}><HistoryOutlined style={{ color: '#ce93d8' }} /> 项目快照</span>}
            extra={<Button size="small" onClick={handleSnapshot} loading={snapshotLoading} className="pill-btn">创建快照</Button>}
            style={{ marginBottom: 16 }}
          >
            {snapshots.length === 0 ? (
              <Text style={{ color: '#9e8a9b', fontSize: 13 }}>暂无快照</Text>
            ) : (
              <List
                size="small"
                dataSource={snapshots.slice(0, 5)}
                renderItem={(s) => (
                  <List.Item style={{ fontSize: 13 }}>
                    <Space>
                      <HistoryOutlined style={{ color: '#ce93d8' }} />
                      <Text style={{ fontSize: 12, color: '#4a3048' }}>{s.name}</Text>
                      <Text style={{ fontSize: 11, color: '#9e8a9b' }}>{new Date(s.created_at).toLocaleString()}</Text>
                    </Space>
                  </List.Item>
                )}
              />
            )}
          </Card>

          {/* Navigation */}
          <Card size="small" className="glass-card" title={<span style={{ color: '#4a3048' }}>回到上一步</span>}>
            <Button onClick={() => navigate('/step/playtest')} icon={<ThunderboltOutlined />} className="pill-btn">
              返回试玩编辑
            </Button>
          </Card>
        </Col>
      </Row>
    </div>
  )
}
