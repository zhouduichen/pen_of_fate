import { useState, useEffect, useCallback } from 'react'
import { useNavigate } from 'react-router-dom'
import {
  Card, Button, Typography, Row, Col, Tag, Space, message, Spin, Input, Modal,
} from 'antd'
import {
  LeftOutlined, RightOutlined, EditOutlined, CheckOutlined, ExportOutlined,
} from '@ant-design/icons'
import { useProjectStore } from '../stores/projectStore'
import { getGameScript, updateGameScriptNode, listAssets } from '../api'
import type { GameScriptNode, GameScriptLine, Asset } from '../types'

const { Title, Text } = Typography
const { TextArea } = Input

export default function PlaytestEdit() {
  const navigate = useNavigate()
  const projectId = useProjectStore(s => s.currentProjectId)!
  const [nodes, setNodes] = useState<GameScriptNode[]>([])
  const [currentNodeIdx, setCurrentNodeIdx] = useState(0)
  const [currentLineIdx, setCurrentLineIdx] = useState(0)
  const [loading, setLoading] = useState(true)
  const [editingLine, setEditingLine] = useState<GameScriptLine | null>(null)
  const [editText, setEditText] = useState('')
  const [assetMap, setAssetMap] = useState<Record<string, Asset>>({})

  const load = useCallback(async () => {
    setLoading(true)
    try {
      const [gs, assetList] = await Promise.all([
        getGameScript(projectId),
        listAssets(projectId),
      ])
      setNodes(gs.nodes || [])
      const map: Record<string, Asset> = {}
      assetList.forEach((a: Asset) => { map[a.id] = a })
      setAssetMap(map)
    } finally {
      setLoading(false)
    }
  }, [projectId])

  useEffect(() => { load() }, [load])

  const currentNode = nodes[currentNodeIdx]
  const currentLine = currentNode?.lines?.[currentLineIdx] || null
  const isLastLine = currentLineIdx >= (currentNode?.lines?.length || 1) - 1
  const hasChoices = (currentNode?.choices?.length || 0) > 0

  const goNext = () => {
    if (!isLastLine) {
      setCurrentLineIdx(i => i + 1)
    } else if (currentNodeIdx < nodes.length - 1 && !hasChoices) {
      setCurrentNodeIdx(i => i + 1)
      setCurrentLineIdx(0)
    }
  }

  const goPrev = () => {
    if (currentLineIdx > 0) {
      setCurrentLineIdx(i => i - 1)
    } else if (currentNodeIdx > 0) {
      setCurrentNodeIdx(i => i - 1)
      const prevNode = nodes[currentNodeIdx - 1]
      setCurrentLineIdx((prevNode?.lines?.length || 1) - 1)
    }
  }

  const goToNode = (nodeId: string) => {
    const idx = nodes.findIndex(n => n.id === nodeId)
    if (idx >= 0) {
      setCurrentNodeIdx(idx)
      setCurrentLineIdx(0)
    }
  }

  const handleEditLine = () => {
    if (currentLine) {
      setEditText(currentLine.text)
      setEditingLine(currentLine)
    }
  }

  const handleSaveEdit = async () => {
    if (!editingLine) return
    const node = currentNode
    const updatedLines = node.lines.map(l =>
      l.id === editingLine.id ? { ...l, text: editText } : l
    )
    try {
      await updateGameScriptNode(projectId, node.id, { lines: updatedLines })
      message.success('台词已更新')
      setEditingLine(null)
      await load()
      setCurrentNodeIdx(currentNodeIdx)
      setCurrentLineIdx(currentLineIdx)
    } catch {
      message.error('保存失败')
    }
  }

  if (loading && nodes.length === 0) {
    return (
      <div className="loading-container">
        <Spin size="large" tip="加载中..." />
      </div>
    )
  }

  return (
    <div style={{ maxWidth: 1000, margin: '0 auto' }}>
      <Title level={3} className="page-title">第四步：试玩编辑</Title>
      <Text className="page-subtitle">
        边玩边改，查看剧情演出效果，随时微调台词和分支。
      </Text>

      <Row gutter={16}>
        {/* Left: Node Tree */}
        <Col span={5}>
          <Card size="small" className="glass-card" title={<span style={{ color: '#4a3048' }}>剧情节点</span>} style={{ maxHeight: 500, overflow: 'auto' }}>
            {nodes.map((n, i) => (
              <div
                key={n.id}
                onClick={() => { setCurrentNodeIdx(i); setCurrentLineIdx(0) }}
                style={{
                  padding: '6px 8px', cursor: 'pointer', borderRadius: 6, marginBottom: 2,
                  background: i === currentNodeIdx ? 'rgba(240, 98, 146, 0.1)' : 'transparent',
                  color: i === currentNodeIdx ? '#f06292' : '#4a3048',
                  fontSize: 13, transition: 'background 0.15s',
                }}
                onMouseEnter={e => { if (i !== currentNodeIdx) (e.currentTarget as HTMLDivElement).style.background = 'rgba(240, 98, 146, 0.04)' }}
                onMouseLeave={e => { if (i !== currentNodeIdx) (e.currentTarget as HTMLDivElement).style.background = 'transparent' }}
              >
                <Text style={{ fontSize: 12, color: '#9e8a9b' }}>{n.chapter_id}: </Text>
                <Text style={{ color: i === currentNodeIdx ? '#f06292' : '#4a3048' }}>{n.id}</Text>
                {(n.choices?.length || 0) > 0 && <Tag color="gold" style={{ marginLeft: 4, fontSize: 10 }}>分支</Tag>}
              </div>
            ))}
          </Card>
        </Col>

        {/* Center: VN Preview */}
        <Col span={12}>
          {/* VN Preview — intentionally dark (game simulation) */}
          <div style={{
            background: '#1a1a2e', borderRadius: 12, minHeight: 420, position: 'relative',
            overflow: 'hidden', marginBottom: 12, boxShadow: '0 4px 20px rgba(0,0,0,0.2)',
          }}>
            {/* Background layer */}
            <div style={{
              position: 'absolute', inset: 0, display: 'flex', alignItems: 'center', justifyContent: 'center',
            }}>
              {(() => {
                const bgAsset = currentNode?.background_ref ? assetMap[currentNode.background_ref] : null
                if (bgAsset?.file_url) {
                  return <img src={bgAsset.file_url} alt="" style={{ width: '100%', height: '100%', objectFit: 'cover', position: 'absolute' }} />
                }
                if (currentNode?.background_ref) {
                  return (
                    <div style={{ textAlign: 'center' }}>
                      <div style={{ fontSize: 48, marginBottom: 8 }}>🏞️</div>
                      <Text style={{ color: '#aaa', fontSize: 12 }}>{currentNode.background_ref}</Text>
                    </div>
                  )
                }
                return <Text style={{ color: '#666' }}>暂无背景</Text>
              })()}
            </div>

            {/* Character sprite layer */}
            {(() => {
              if (!currentLine?.character_id) return null
              const charName = currentLine.character_id.replace('char_', '')
              const spriteId = currentLine.expression
                ? `sprite_${charName}_${currentLine.expression}`
                : null
              const spriteAsset = spriteId ? assetMap[spriteId] : null
              return (
                <div style={{
                  position: 'absolute', bottom: 170, left: '50%', transform: 'translateX(-50%)',
                  textAlign: 'center', height: '60%',
                }}>
                  {spriteAsset?.file_url ? (
                    <img src={spriteAsset.file_url} alt="" style={{ height: '100%' }} />
                  ) : (
                    <>
                      <div style={{ fontSize: 64 }}>🧑</div>
                      <Text style={{ color: '#ffb74d', fontSize: 13, display: 'block' }}>{currentLine.character_id}</Text>
                      {currentLine.expression && <Tag style={{ fontSize: 11 }}>{currentLine.expression}</Tag>}
                    </>
                  )}
                </div>
              )
            })()}

            {/* Dialogue box */}
            <div style={{
              position: 'absolute', bottom: 0, left: 0, right: 0,
              padding: '20px 24px 16px',
              background: 'linear-gradient(transparent, rgba(0,0,0,0.88) 35%)',
            }}>
              {currentLine?.character_id && (
                <Text style={{ color: '#ffb74d', fontSize: 15, fontWeight: 'bold', display: 'block', marginBottom: 4 }}>
                  {currentLine.character_id.replace('char_', '')}
                </Text>
              )}
              <Text style={{ color: '#fff', fontSize: 15, lineHeight: 1.8, display: 'block', minHeight: 50 }}>
                {currentLine?.text || '（旁白）'}
              </Text>
            </div>

            {/* Choices overlay */}
            {hasChoices && isLastLine && (
              <div style={{
                position: 'absolute', bottom: 180, left: '50%', transform: 'translateX(-50%)',
                display: 'flex', gap: 12,
              }}>
                {currentNode.choices.map(c => (
                  <Button
                    key={c.id}
                    onClick={() => goToNode(c.target_node_id)}
                    className="pill-btn"
                    style={{
                      background: 'rgba(255,255,255,0.12)', border: '1px solid rgba(255,255,255,0.25)',
                      color: '#fff',
                    }}
                  >
                    {c.text}
                  </Button>
                ))}
              </div>
            )}
          </div>

          {/* Controls */}
          <div style={{ display: 'flex', justifyContent: 'center', gap: 12, marginBottom: 8 }}>
            <Button className="pill-btn" icon={<LeftOutlined />} onClick={goPrev}>上一句</Button>
            <Text style={{ lineHeight: '32px', color: '#9e8a9b' }}>
              节点 {currentNodeIdx + 1}/{nodes.length} · 台词 {currentLineIdx + 1}/{currentNode?.lines?.length || 0}
            </Text>
            <Button className="pill-btn" icon={<RightOutlined />} onClick={goNext} disabled={isLastLine && hasChoices}>下一句</Button>
          </div>

          {/* Current position info */}
          <Card size="small" className="glass-card" style={{ marginBottom: 8 }}>
            <Space>
              <Tag color="pink">当前：{currentNode?.id}</Tag>
              {currentNode?.scene_id && <Tag>{currentNode.scene_id}</Tag>}
              {currentNode?.bgm_ref && <Tag color="purple">🎵 {currentNode.bgm_ref}</Tag>}
              {currentLine?.emotion && <Tag color="gold">{currentLine.emotion}</Tag>}
              {currentNode?.choices && currentNode.choices.length > 0 && (
                <Tag color="orange">选择分支：{currentNode.choices.length}</Tag>
              )}
            </Space>
          </Card>

          {/* Edit line */}
          <Card
            size="small"
            className="glass-card"
            title={<span style={{ color: '#4a3048' }}>编辑当前台词</span>}
            extra={<Button icon={<EditOutlined />} onClick={handleEditLine} className="pill-btn">编辑</Button>}
          >
            <Text style={{ color: '#4a3048' }}>{currentLine?.text || '（无台词）'}</Text>
          </Card>

          <Modal
            title="编辑台词"
            open={!!editingLine}
            onOk={handleSaveEdit}
            onCancel={() => setEditingLine(null)}
            okText="保存"
            cancelText="取消"
            destroyOnClose
          >
            <TextArea rows={4} value={editText} onChange={e => setEditText(e.target.value)} />
          </Modal>
        </Col>

        {/* Right: Node detail */}
        <Col span={7}>
          <Card size="small" className="glass-card" title={<span style={{ color: '#4a3048' }}>节点详情</span>} style={{ marginBottom: 12 }}>
            <Space direction="vertical" style={{ width: '100%' }}>
              <div><Text strong style={{ color: '#4a3048' }}>节点 ID：</Text><Text style={{ color: '#4a3048' }}>{currentNode?.id}</Text></div>
              <div><Text strong style={{ color: '#4a3048' }}>章节：</Text><Text style={{ color: '#4a3048' }}>{currentNode?.chapter_id}</Text></div>
              <div><Text strong style={{ color: '#4a3048' }}>场景：</Text><Text style={{ color: '#4a3048' }}>{currentNode?.scene_id}</Text></div>
              <div><Text strong style={{ color: '#4a3048' }}>背景：</Text><Text style={{ color: '#4a3048' }}>{currentNode?.background_ref || '无'}</Text></div>
              <div><Text strong style={{ color: '#4a3048' }}>BGM：</Text><Text style={{ color: '#4a3048' }}>{currentNode?.bgm_ref || '无'}</Text></div>
              <div><Text strong style={{ color: '#4a3048' }}>台词数：</Text><Text style={{ color: '#4a3048' }}>{currentNode?.lines?.length || 0}</Text></div>
              {currentNode?.choices && currentNode.choices.length > 0 && (
                <div>
                  <Text strong style={{ color: '#4a3048' }}>选择分支：</Text>
                  {currentNode.choices.map(c => (
                    <div key={c.id} style={{ marginLeft: 8, fontSize: 13 }}>
                      → "{c.text}" → <Tag>{c.target_node_id}</Tag>
                    </div>
                  ))}
                </div>
              )}
            </Space>
          </Card>

          {currentNodeIdx === nodes.length - 1 && isLastLine && !hasChoices && (
            <Card className="solid-card" style={{ border: '1px solid #f06292', background: 'rgba(240, 98, 146, 0.04)' }}>
              <Text strong style={{ color: '#4a3048' }}>试玩到达结局</Text>
              <div style={{ marginTop: 8 }}>
                <Button type="primary" onClick={() => navigate('/step/export')} icon={<ExportOutlined />} className="pill-btn">
                  进入导出发布
                </Button>
              </div>
            </Card>
          )}
        </Col>
      </Row>
    </div>
  )
}
