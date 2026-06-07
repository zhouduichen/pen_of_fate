import { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import {
  Card, Button, Typography, Spin, Tabs, Tag, Space, Descriptions, Divider, message, Collapse,
} from 'antd'
import {
  CheckOutlined, CloseOutlined, ReloadOutlined, RightOutlined, ThunderboltOutlined,
} from '@ant-design/icons'
import { useProjectStore } from '../stores/projectStore'
import { listCandidates, acceptCandidate, rejectCandidate, getActiveRefs } from '../api'
import type { Candidate } from '../types'

const { Title, Text } = Typography

export default function CoreConfirm() {
  const navigate = useNavigate()
  const projectId = useProjectStore(s => s.currentProjectId)!
  const [candidates, setCandidates] = useState<Candidate[]>([])
  const [activeRefs, setActiveRefs] = useState<Record<string, any>>({})
  const [loading, setLoading] = useState(true)
  const [confirming, setConfirming] = useState<string | null>(null)
  const [allConfirmed, setAllConfirmed] = useState(false)

  const load = async () => {
    setLoading(true)
    try {
      const [cands, refs] = await Promise.all([
        listCandidates(projectId),
        getActiveRefs(projectId),
      ])
      setCandidates(cands.filter(c => c.status === 'pending'))
      setActiveRefs(refs)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => { load() }, [projectId])

  const handleAccept = async (candidate: Candidate) => {
    setConfirming(candidate.id)
    try {
      await acceptCandidate(projectId, candidate.id)
      message.success(`已确认：${candidate.candidate_type}`)
      await load()
    } catch (e: any) {
      message.error('确认失败')
    } finally {
      setConfirming(null)
    }
  }

  const handleReject = async (candidate: Candidate) => {
    await rejectCandidate(projectId, candidate.id)
    message.info(`已拒绝：${candidate.candidate_type}`)
    await load()
  }

  useEffect(() => {
    if (Object.keys(activeRefs).length >= 4) {
      setAllConfirmed(true)
    }
  }, [activeRefs])

  const renderCandidateContent = (c: Candidate) => {
    const data = c.payload_json
    if (!data) return <Text>无数据</Text>
    if (c.candidate_type === 'story') {
      return (
        <div>
          <Title level={5} style={{ color: '#4a3048' }}>{data.title}</Title>
          <Text>类型：{data.type} | 基调：{data.tone}</Text>
          <Divider style={{ borderColor: 'rgba(224, 176, 208, 0.35)' }} />
          <Text>{data.synopsis}</Text>
          <Divider style={{ borderColor: 'rgba(224, 176, 208, 0.35)' }} />
          <Text strong>章节：</Text>
          <ul>{data.chapters?.map((ch: any) => <li key={ch.id}><Text>{ch.title} — {ch.summary}</Text></li>)}</ul>
        </div>
      )
    }
    if (c.candidate_type === 'character') {
      return (
        <Space direction="vertical" style={{ width: '100%' }}>
          {(Array.isArray(data) ? data : []).map((ch: any) => (
            <div key={ch.id} className="glass-card" style={{ padding: '12px 16px' }}>
              <Text strong style={{ color: '#f06292', fontSize: 15 }}>{ch.name}</Text>
              <Text style={{ color: '#9e8a9b', fontSize: 12, marginLeft: 8 }}>{ch.role}</Text>
              <div style={{ marginTop: 8, fontSize: 13, color: '#4a3048', lineHeight: 1.8 }}>
                <Text>性格：{ch.personality}</Text><br />
                <Text>外貌：{ch.appearance}</Text><br />
                <Text>声线：{ch.voice_suggestion}</Text>
              </div>
            </div>
          ))}
        </Space>
      )
    }
    if (c.candidate_type === 'scene') {
      return (
        <Space direction="vertical" style={{ width: '100%' }}>
          {(Array.isArray(data) ? data : []).map((sc: any) => (
            <div key={sc.id} className="glass-card" style={{ padding: '12px 16px' }}>
              <Text strong style={{ color: '#4a3048', fontSize: 15 }}>{sc.name}</Text>
              <div style={{ marginTop: 6, fontSize: 13, color: '#4a3048', lineHeight: 1.8 }}>
                <Text>频率：{sc.frequency} | 重要度：{(sc.importance * 100).toFixed(0)}%</Text><br />
                <Text>氛围：{sc.atmosphere}</Text><br />
                <Text>变体：{sc.variants?.join('、')}</Text>
              </div>
            </div>
          ))}
        </Space>
      )
    }
    if (c.candidate_type === 'emotion') {
      return (
        <div>
          <Text strong>基础情绪标签：</Text>
          <Space wrap style={{ marginTop: 8 }}>{(data.basic_tags || []).map((t: string) => <Tag key={t}>{t}</Tag>)}</Space>
          <Divider style={{ borderColor: 'rgba(224, 176, 208, 0.35)' }} />
          <Text strong>节点情绪数量：{data.nodes?.length || 0}</Text>
          <Collapse
            size="small"
            items={[{
              key: 'node-list',
              label: '查看详情',
              children: <pre style={{ fontSize: 12, maxHeight: 300, overflow: 'auto' }}>{JSON.stringify(data.nodes, null, 2)}</pre>,
            }]}
            style={{ marginTop: 8 }}
          />
        </div>
      )
    }
    return <pre>{JSON.stringify(data, null, 2)}</pre>
  }

  const typeLabels: Record<string, string> = {
    story: '剧情结构',
    character: '角色设计',
    scene: '场景设计',
    emotion: '情绪与氛围',
  }

  if (loading && candidates.length === 0) {
    return (
      <div className="loading-container">
        <Spin size="large" tip="加载中..." />
      </div>
    )
  }

  return (
    <div className="page-container">
      <Title level={3} className="page-title">第二步：核心确认</Title>
      <Text className="page-subtitle">
        系统已为你生成推荐方案，请审核并确认剧情、角色、场景和情绪设定。
      </Text>

      {allConfirmed && (
        <Card className="solid-card" style={{ marginBottom: 16, border: '1px solid #f06292', background: 'rgba(240, 98, 146, 0.04)' }}>
          <Space>
            <ThunderboltOutlined style={{ fontSize: 20, color: '#f06292' }} />
            <Text strong style={{ color: '#4a3048' }}>所有核心内容已确认！</Text>
          </Space>
          <div style={{ marginTop: 8 }}>
            <Button type="primary" onClick={() => navigate('/step/assets')} icon={<RightOutlined />} className="pill-btn">
              进入素材处理
            </Button>
          </div>
        </Card>
      )}

      <Tabs
        items={['story', 'character', 'scene', 'emotion'].map(type => ({
          key: type,
          label: (
            <span>
              {typeLabels[type]}
              {activeRefs[type] ? <Tag color="pink" style={{ marginLeft: 4 }}>已确认</Tag> : null}
            </span>
          ),
          children: (
            <div>
              {candidates.filter(c => c.candidate_type === type).map(c => (
                <Card
                  key={c.id}
                  className="glass-card"
                  style={{ marginBottom: 12 }}
                  actions={[
                    activeRefs[type] ? (
                      <Button type="text" disabled><CheckOutlined style={{ color: '#f06292' }} /> 已确认</Button>
                    ) : (
                      <Button
                        type="text"
                        icon={<CheckOutlined />}
                        loading={confirming === c.id}
                        onClick={() => handleAccept(c)}
                        style={{ color: '#f06292' }}
                      >
                        确认此方案
                      </Button>
                    ),
                    <Button type="text" icon={<CloseOutlined />} onClick={() => handleReject(c)} disabled={!!activeRefs[type]}>
                      拒绝
                    </Button>,
                    <Button type="text" icon={<ReloadOutlined />}>换一批</Button>,
                  ]}
                >
                  <div style={{ marginBottom: 8 }}>
                    <Tag color="pink">置信度 {(c.confidence * 100).toFixed(0)}%</Tag>
                    <Tag>{c.status}</Tag>
                  </div>
                  {renderCandidateContent(c)}
                </Card>
              ))}
              {candidates.filter(c => c.candidate_type === type).length === 0 && activeRefs[type] && (
                <Card className="glass-card"><Text type="secondary">已确认，无需再次操作。</Text></Card>
              )}
              {candidates.filter(c => c.candidate_type === type).length === 0 && !activeRefs[type] && (
                <Card className="glass-card"><Text type="secondary">未找到该类型的候选，请先完成导入分析。</Text></Card>
              )}
            </div>
          ),
        }))}
      />
    </div>
  )
}
