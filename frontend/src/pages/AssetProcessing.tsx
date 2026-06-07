import { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import {
  Card, Button, Typography, Row, Col, Tag, Space, message, Spin, Tabs, Upload, Modal, Select,
} from 'antd'
import {
  DeleteOutlined, InboxOutlined,
  ThunderboltOutlined, RightOutlined, PlayCircleOutlined,
} from '@ant-design/icons'
import { useProjectStore } from '../stores/projectStore'
import { listAssets, uploadAsset, deleteAsset, generateGameScript } from '../api'
import type { Asset } from '../types'

const { Title, Text } = Typography
const { Dragger } = Upload

const TYPE_OPTIONS = [
  { value: 'background', label: '背景图' },
  { value: 'character_sprite', label: '角色立绘' },
  { value: 'bgm', label: 'BGM' },
]

export default function AssetProcessing() {
  const navigate = useNavigate()
  const projectId = useProjectStore(s => s.currentProjectId)!
  const [assets, setAssets] = useState<Asset[]>([])
  const [loading, setLoading] = useState(true)
  const [uploading, setUploading] = useState(false)
  const [uploadType, setUploadType] = useState('background')
  const [generating, setGenerating] = useState(false)
  const [gsDone, setGsDone] = useState(false)

  const load = async () => {
    setLoading(true)
    try {
      const a = await listAssets(projectId)
      setAssets(a)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => { load() }, [projectId])

  const handleUpload = async (file: File) => {
    setUploading(true)
    try {
      await uploadAsset(projectId, file, uploadType)
      message.success('上传成功')
      await load()
    } catch (e: any) {
      message.error('上传失败：' + (e?.response?.data?.detail || e.message))
    } finally {
      setUploading(false)
    }
    return false
  }

  const handleDelete = (asset: Asset) => {
    Modal.confirm({
      title: '确认删除',
      content: `确定要删除素材 "${asset.id}" 吗？`,
      okText: '删除',
      cancelText: '取消',
      onOk: async () => {
        try {
          await deleteAsset(projectId, asset.id)
          message.success('已删除')
          await load()
        } catch {
          message.error('删除失败')
        }
      },
    })
  }

  const handleGenerateGameScript = async () => {
    setGenerating(true)
    try {
      await generateGameScript(projectId)
      message.success('游戏剧本生成成功！')
      setGsDone(true)
    } catch {
      message.error('生成失败')
    } finally {
      setGenerating(false)
    }
  }

  const renderAssetCard = (a: Asset) => (
    <Card
      size="small"
      key={a.id}
      hoverable
      className="glass-card"
      cover={
        a.asset_type === 'bgm' ? (
          <div style={{ height: 80, display: 'flex', alignItems: 'center', justifyContent: 'center', flexDirection: 'column', gap: 4, background: 'rgba(240, 98, 146, 0.04)', borderRadius: '16px 16px 0 0' }}>
            <span style={{ fontSize: 28 }}>🎵</span>
            {a.file_url && (
              <audio controls style={{ height: 32, width: '90%' }}>
                <source src={a.file_url} />
              </audio>
            )}
          </div>
        ) : a.thumbnail_url ? (
          <img src={a.thumbnail_url} alt={a.id} style={{ width: '100%', height: 120, objectFit: 'cover', borderRadius: '16px 16px 0 0' }} />
        ) : a.file_url ? (
          <img src={a.file_url} alt={a.id} style={{ width: '100%', height: 120, objectFit: 'cover', borderRadius: '16px 16px 0 0' }} />
        ) : (
          <div style={{ height: 120, background: 'rgba(240, 98, 146, 0.04)', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: 12, color: '#9e8a9b', borderRadius: '16px 16px 0 0' }}>
            {a.asset_type === 'background' ? '🖼' : a.asset_type === 'character_sprite' ? '🧑' : '🎵'} {a.id}
          </div>
        )
      }
      actions={[
        <Button type="text" danger icon={<DeleteOutlined />} onClick={() => handleDelete(a)} key="del" />,
      ]}
    >
      <Space direction="vertical" size={2}>
        <Text style={{ fontSize: 12, color: '#4a3048' }} ellipsis>{a.owner_id || a.id}</Text>
        <Space size={4}>
          {a.source === 'upload' && <Tag color="pink" style={{ fontSize: 10 }}>上传</Tag>}
          {a.source === 'built_in' && <Tag color="orange" style={{ fontSize: 10 }}>内置</Tag>}
          {a.source === 'mock' && <Tag style={{ fontSize: 10 }}>占位</Tag>}
          {a.asset_type === 'character_sprite' && a.owner_id && <Tag style={{ fontSize: 10 }}>{a.owner_id}</Tag>}
          {a.asset_type === 'bgm' && a.owner_id && <Tag color="purple" style={{ fontSize: 10 }}>{a.owner_id}</Tag>}
        </Space>
      </Space>
    </Card>
  )

  const backgrounds = assets.filter(a => a.asset_type === 'background')
  const sprites = assets.filter(a => a.asset_type === 'character_sprite')
  const bgms = assets.filter(a => a.asset_type === 'bgm')

  return (
    <div style={{ maxWidth: 1000, margin: '0 auto' }}>
      <Title level={3} className="page-title">第三步：素材处理</Title>
      <Text className="page-subtitle">
        上传和管理游戏素材。支持 PNG/JPG/WebP 图片和 MP3/OGG/WAV 音频。
      </Text>

      {/* Upload zone */}
      <Card size="small" className="glass-card" style={{ marginBottom: 16 }}>
        <Space style={{ marginBottom: 12 }}>
          <Text strong style={{ color: '#4a3048' }}>上传素材：</Text>
          <Select value={uploadType} onChange={setUploadType} options={TYPE_OPTIONS} style={{ width: 140 }} />
        </Space>
        <Dragger
          accept={uploadType === 'bgm' ? '.mp3,.ogg,.wav,.m4a,.flac' : '.png,.jpg,.jpeg,.webp'}
          showUploadList={false}
          beforeUpload={(file) => { handleUpload(file); return false }}
          disabled={uploading}
          style={{ background: 'rgba(255,255,255,0.5)', borderColor: 'rgba(224, 176, 208, 0.35)', borderRadius: 16 }}
        >
          <p className="ant-upload-drag-icon"><InboxOutlined style={{ color: '#f06292' }} /></p>
          <p className="ant-upload-text" style={{ color: '#4a3048' }}>{uploading ? '上传中...' : '点击或拖放文件到此处'}</p>
          <p className="ant-upload-hint" style={{ color: '#9e8a9b' }}>
            {uploadType === 'bgm' ? '支持 MP3 / OGG / WAV 格式' : '支持 PNG / JPG / WebP 格式'}
          </p>
        </Dragger>
      </Card>

      {/* Asset tabs */}
      <Spin spinning={loading}>
        <Tabs
          items={[
            {
              key: 'backgrounds',
              label: `背景图 (${backgrounds.length})`,
              children: (
                <Row gutter={[12, 12]}>
                  {backgrounds.map(a => <Col span={8} key={a.id}>{renderAssetCard(a)}</Col>)}
                  {backgrounds.length === 0 && <Col span={24}><Text type="secondary">暂无背景素材，请上传或生成游戏剧本后重试</Text></Col>}
                </Row>
              ),
            },
            {
              key: 'sprites',
              label: `角色立绘 (${sprites.length})`,
              children: (
                <Row gutter={[12, 12]}>
                  {sprites.map(a => <Col span={6} key={a.id}>{renderAssetCard(a)}</Col>)}
                  {sprites.length === 0 && <Col span={24}><Text type="secondary">暂无角色立绘</Text></Col>}
                </Row>
              ),
            },
            {
              key: 'bgm',
              label: `BGM (${bgms.length})`,
              children: (
                <Row gutter={[12, 12]}>
                  {bgms.map(a => <Col span={8} key={a.id}>{renderAssetCard(a)}</Col>)}
                  {bgms.length === 0 && <Col span={24}><Text type="secondary">暂无 BGM</Text></Col>}
                </Row>
              ),
            },
          ]}
        />
      </Spin>

      {/* Generate GameScript */}
      <Card className="glass-card" style={{ marginTop: 24, border: '1px solid #f06292' }}>
        <Space direction="vertical" style={{ width: '100%' }}>
          <Text strong style={{ color: '#4a3048', fontSize: 16 }}>
            <ThunderboltOutlined style={{ marginRight: 8, color: '#ffb74d' }} />
            生成游戏剧本
          </Text>
          <Text style={{ color: '#9e8a9b' }}>基于已确认的剧情、角色、场景和素材，生成可试玩的 GameScript。</Text>
          {gsDone ? (
            <div>
              <Tag color="pink" style={{ marginBottom: 8 }}>剧本已生成</Tag><br />
              <Button type="primary" onClick={() => navigate('/step/playtest')} icon={<PlayCircleOutlined />} className="pill-btn">
                进入试玩编辑
              </Button>
            </div>
          ) : (
            <Button type="primary" onClick={handleGenerateGameScript} loading={generating} icon={<RightOutlined />} className="pill-btn">
              {generating ? '生成中...' : '生成游戏剧本'}
            </Button>
          )}
        </Space>
      </Card>
    </div>
  )
}
