import { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import { Card, Button, Typography, Space, Modal, Input, message, Row, Col, Tag, Spin } from 'antd'
import {
  PlusOutlined, EditOutlined, RightOutlined, ClockCircleOutlined,
} from '@ant-design/icons'
import { useProjectStore } from '../stores/projectStore'
import { listProjects, createProject } from '../api'
import type { Project } from '../types'

const { Title, Text } = Typography

const STAGE_LABELS: Record<string, string> = {
  import: '导入分析',
  confirm: '核心确认',
  assets: '素材处理',
  playtest: '试玩编辑',
  export: '导出发布',
}

export default function ProjectList() {
  const navigate = useNavigate()
  const setCurrentProject = useProjectStore(s => s.setCurrentProject)
  const [projects, setProjects] = useState<Project[]>([])
  const [loading, setLoading] = useState(true)
  const [modalOpen, setModalOpen] = useState(false)
  const [newName, setNewName] = useState('')
  const [newDesc, setNewDesc] = useState('')
  const [creating, setCreating] = useState(false)

  const load = async () => {
    setLoading(true)
    try {
      const data = await listProjects()
      setProjects(data)
    } catch {
      message.error('加载项目列表失败')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => { load() }, [])

  const handleSelect = (project: Project) => {
    setCurrentProject(project.id)
    navigate('/step/import')
  }

  const handleCreate = async () => {
    if (!newName.trim()) {
      message.warning('请输入项目名称')
      return
    }
    setCreating(true)
    try {
      const result = await createProject(newName.trim(), newDesc.trim())
      message.success('项目已创建')
      setModalOpen(false)
      setNewName('')
      setNewDesc('')
      setCurrentProject(result.id)
      navigate('/step/import')
    } catch (e: any) {
      message.error('创建失败：' + (e?.response?.data?.detail || e.message))
    } finally {
      setCreating(false)
    }
  }

  if (loading) {
    return (
      <div className="loading-container">
        <Spin size="large" tip="加载中..." />
      </div>
    )
  }

  return (
    <div style={{ maxWidth: 800, margin: '40px auto' }}>
      {/* Brand header */}
      <div style={{ textAlign: 'center', marginBottom: 40 }}>
        <div style={{
          width: 64, height: 64, borderRadius: 20,
          background: 'linear-gradient(135deg, #f06292, #ec407a)',
          display: 'flex', alignItems: 'center', justifyContent: 'center',
          margin: '0 auto 16px',
          boxShadow: '0 6px 24px rgba(240, 98, 146, 0.35)',
        }}>
          <EditOutlined style={{ color: '#fff', fontSize: 28 }} />
        </div>
        <Title level={2} className="page-title" style={{ marginBottom: 4 }}>缘之笔</Title>
        <Text style={{ color: '#9e8a9b', fontSize: 15, letterSpacing: '0.05em' }}>Pen of Fate</Text>
        <div style={{ marginTop: 8, maxWidth: 400, margin: '8px auto 0', color: '#9e8a9b', fontSize: 14, lineHeight: 1.6 }}>
          选择或创建一个项目，开始你的 Galgame 创作之旅。
        </div>
      </div>

      {/* Action bar */}
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 16 }}>
        <Text strong style={{ fontSize: 16, color: '#4a3048' }}>
          我的项目
          <Text style={{ color: '#9e8a9b', fontWeight: 400, marginLeft: 8, fontSize: 14 }}>({projects.length})</Text>
        </Text>
        <Button type="primary" icon={<PlusOutlined />} onClick={() => setModalOpen(true)} className="pill-btn">
          新建项目
        </Button>
      </div>

      {/* Project list */}
      {projects.length === 0 ? (
        <Card className="glass-card" style={{ textAlign: 'center', padding: '40px 24px' }}>
          <div className="empty-state-icon">📖</div>
          <div className="empty-state-text">还没有项目。点击「新建项目」开始创作你的第一部 Galgame。</div>
          <Button
            type="primary"
            icon={<PlusOutlined />}
            onClick={() => setModalOpen(true)}
            className="pill-btn"
            style={{ marginTop: 16 }}
          >
            新建项目
          </Button>
        </Card>
      ) : (
        <Row gutter={[16, 16]}>
          {projects.map(p => (
            <Col span={24} key={p.id}>
              <Card
                hoverable
                className="glass-card"
                onClick={() => handleSelect(p)}
                style={{ cursor: 'pointer' }}
              >
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                  <Space direction="vertical" size={4} style={{ flex: 1 }}>
                    <Text strong style={{ fontSize: 16, color: '#4a3048' }}>{p.name}</Text>
                    {p.description && (
                      <Text style={{ color: '#9e8a9b', fontSize: 13 }}>{p.description}</Text>
                    )}
                    <Space size={12}>
                      <Tag color="pink" style={{ fontSize: 11 }}>
                        {STAGE_LABELS[p.current_stage] || p.current_stage}
                      </Tag>
                      {p.created_at && (
                        <Text style={{ color: '#ce93d8', fontSize: 12 }}>
                          <ClockCircleOutlined style={{ marginRight: 4 }} />
                          {new Date(p.created_at).toLocaleDateString()}
                        </Text>
                      )}
                    </Space>
                  </Space>
                  <Button
                    type="primary"
                    shape="circle"
                    icon={<RightOutlined />}
                    onClick={(e) => { e.stopPropagation(); handleSelect(p) }}
                    style={{ minWidth: 40 }}
                  />
                </div>
              </Card>
            </Col>
          ))}
        </Row>
      )}

      {/* Create project modal */}
      <Modal
        title={<span style={{ color: '#4a3048' }}>新建项目</span>}
        open={modalOpen}
        onOk={handleCreate}
        onCancel={() => { setModalOpen(false); setNewName(''); setNewDesc('') }}
        okText="创建"
        cancelText="取消"
        confirmLoading={creating}
        destroyOnClose
      >
        <Space direction="vertical" style={{ width: '100%' }} size="middle">
          <div>
            <Text style={{ display: 'block', marginBottom: 4, color: '#4a3048' }}>项目名称</Text>
            <Input
              value={newName}
              onChange={e => setNewName(e.target.value)}
              placeholder="例如：夏日的约定"
              maxLength={50}
              showCount
            />
          </div>
          <div>
            <Text style={{ display: 'block', marginBottom: 4, color: '#4a3048' }}>故事简介（可选）</Text>
            <Input.TextArea
              value={newDesc}
              onChange={e => setNewDesc(e.target.value)}
              placeholder="简单描述你的故事..."
              rows={3}
              maxLength={200}
              showCount
            />
          </div>
        </Space>
      </Modal>
    </div>
  )
}
