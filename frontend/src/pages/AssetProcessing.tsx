import { useState, useEffect, useRef } from 'react'
import { useNavigate } from 'react-router-dom'
import {
  Card, Button, Typography, Row, Col, Tag, Space, message, Spin, Tabs, Upload, Modal, Select, Alert, Input,
} from 'antd'
import {
  AudioOutlined, CheckCircleOutlined, DeleteOutlined, ExperimentOutlined, InboxOutlined, PictureOutlined,
  SyncOutlined, WarningOutlined,
  ThunderboltOutlined, RightOutlined, PlayCircleOutlined,
} from '@ant-design/icons'
import { useProjectStore } from '../stores/projectStore'
import {
  listAssets, uploadAsset, deleteAsset, generateGameScript,
  getVoiceStatus, listVoiceProfiles, generateVoice,
  getComfyUIStatus, generateComfyUIImage, trainComfyUILora, retryComfyUI,
} from '../api'
import type { Asset, ComfyUIStatus, VoiceModelStatus, VoiceProfile } from '../types'

const { Title, Text } = Typography
const { Dragger } = Upload

const TYPE_OPTIONS = [
  { value: 'background', label: '背景图' },
  { value: 'character_sprite', label: '角色立绘' },
  { value: 'reference', label: '参考图' },
  { value: 'bgm', label: 'BGM' },
  { value: 'voice', label: '角色语音' },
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
  const [voiceStatus, setVoiceStatus] = useState<VoiceModelStatus | null>(null)
  const [voiceProfiles, setVoiceProfiles] = useState<VoiceProfile[]>([])
  const [voiceGenerating, setVoiceGenerating] = useState<string | null>(null)
  const [comfyStatus, setComfyStatus] = useState<ComfyUIStatus | null>(null)
  const [comfyLoading, setComfyLoading] = useState(false)
  const [selectedReferenceId, setSelectedReferenceId] = useState('')
  const [characterId, setCharacterId] = useState('')
  const [triggerWord, setTriggerWord] = useState('')
  const [loraName, setLoraName] = useState('')
  const [outfitRequest, setOutfitRequest] = useState('')
  const [extraPrompt, setExtraPrompt] = useState('')
  const [comfyGenerating, setComfyGenerating] = useState(false)
  const [loraTraining, setLoraTraining] = useState(false)
  const comfyRetryRef = useRef<ReturnType<typeof setTimeout> | null>(null)
  const comfyRetryCount = useRef(0)
  const MAX_COMFY_RETRIES = 20 // ~60 seconds total

  const load = async () => {
    setLoading(true)
    try {
      const [a, status, profiles, comfy] = await Promise.all([
        listAssets(projectId),
        getVoiceStatus(projectId),
        listVoiceProfiles(projectId),
        getComfyUIStatus(projectId).catch(() => null),
      ])
      setAssets(a)
      setVoiceStatus(status)
      setVoiceProfiles(profiles)
      setComfyStatus(comfy)
      if (!comfy?.server?.connected) {
        loadComfyStatus(true)
      }
    } finally {
      setLoading(false)
    }
  }

  const loadComfyStatus = async (retry = false) => {
    setComfyLoading(true)
    try {
      const result = await getComfyUIStatus(projectId)
      setComfyStatus(result)
      comfyRetryCount.current = 0
      if (comfyRetryRef.current) {
        clearTimeout(comfyRetryRef.current)
        comfyRetryRef.current = null
      }
    } catch {
      setComfyStatus(null)
      if (retry && comfyRetryCount.current < MAX_COMFY_RETRIES) {
        comfyRetryCount.current++
        comfyRetryRef.current = setTimeout(() => loadComfyStatus(true), 3000)
      }
    } finally {
      setComfyLoading(false)
    }
  }

  useEffect(() => { load(); return () => {
    if (comfyRetryRef.current) clearTimeout(comfyRetryRef.current)
  } }, [projectId])

  const handleUpload = async (file: File) => {
    setUploading(true)
    try {
      const created = await uploadAsset(projectId, file, uploadType)
      if (uploadType !== 'bgm' && uploadType !== 'voice') {
        setSelectedReferenceId(created.id)
      }
      message.success('上传成功')
      await load()
    } catch (e: any) {
      message.error('上传失败：' + (e?.response?.data?.detail || e.message))
    } finally {
      setUploading(false)
    }
    return false
  }

  const inferCharacterId = () => {
    const selected = assets.find(a => a.id === selectedReferenceId)
    return characterId || selected?.owner_id || ''
  }

  const handleTrainLora = async () => {
    if (!selectedReferenceId) {
      message.warning('请选择参考图')
      return
    }
    setLoraTraining(true)
    try {
      const inferred = inferCharacterId()
      const result = await trainComfyUILora(projectId, {
        reference_asset_id: selectedReferenceId,
        character_id: inferred,
        trigger_word: triggerWord || inferred,
        lora_name: loraName || (inferred ? `${inferred}_lora` : ''),
      })
      setLoraName(result.profile.lora_name)
      message.success(result.profile.mode === 'reference_adapter' ? '已登记参考图 Profile' : 'LoRA 训练完成')
      await load()
    } catch (e: any) {
      message.error('LoRA 处理失败：' + (e?.response?.data?.detail || e.message))
    } finally {
      setLoraTraining(false)
    }
  }

  const handleComfyGenerate = async () => {
    if (!selectedReferenceId) {
      message.warning('请选择参考图')
      return
    }
    setComfyGenerating(true)
    try {
      const inferred = inferCharacterId()
      await generateComfyUIImage(projectId, {
        reference_asset_id: selectedReferenceId,
        character_id: inferred,
        owner_id: inferred,
        outfit_request: outfitRequest,
        extra_prompt: extraPrompt,
        lora_name: loraName,
        asset_type: 'character_sprite',
        owner_type: 'character',
      })
      message.success('ComfyUI 生成完成')
      await load()
    } catch (e: any) {
      message.error('ComfyUI 生成失败：' + (e?.response?.data?.detail || e.message))
    } finally {
      setComfyGenerating(false)
    }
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

  const handleGenerateVoice = async (profile: VoiceProfile) => {
    setVoiceGenerating(profile.id)
    try {
      await generateVoice(projectId, { character_id: profile.id })
      message.success(`已生成 ${profile.name || profile.id} 的语音试听`)
      await load()
    } catch (e: any) {
      message.error('语音生成失败：' + (e?.response?.data?.detail || e.message))
    } finally {
      setVoiceGenerating(null)
    }
  }

  const renderAssetCard = (a: Asset) => (
    <Card
      size="small"
      key={a.id}
      hoverable
      className="glass-card"
      cover={
        a.asset_type === 'bgm' || a.asset_type === 'voice' ? (
          <div style={{ height: 80, display: 'flex', alignItems: 'center', justifyContent: 'center', flexDirection: 'column', gap: 4, background: 'rgba(240, 98, 146, 0.04)', borderRadius: '16px 16px 0 0' }}>
            <AudioOutlined style={{ fontSize: 24, color: '#f06292' }} />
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
            {a.id}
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
          {a.source === 'ai_generated' && <Tag color="green" style={{ fontSize: 10 }}>ComfyUI</Tag>}
          {a.source === 'mock' && <Tag style={{ fontSize: 10 }}>占位</Tag>}
          {a.metadata_json?.comfyui_profile && <Tag color="blue" style={{ fontSize: 10 }}>Profile</Tag>}
          {a.asset_type === 'character_sprite' && a.owner_id && <Tag style={{ fontSize: 10 }}>{a.owner_id}</Tag>}
          {a.asset_type === 'bgm' && a.owner_id && <Tag color="purple" style={{ fontSize: 10 }}>{a.owner_id}</Tag>}
          {a.asset_type === 'voice' && a.owner_id && <Tag color="blue" style={{ fontSize: 10 }}>{a.owner_id}</Tag>}
        </Space>
      </Space>
    </Card>
  )

  const backgrounds = assets.filter(a => a.asset_type === 'background')
  const sprites = assets.filter(a => a.asset_type === 'character_sprite')
  const references = assets.filter(a => a.asset_type === 'reference')
  const bgms = assets.filter(a => a.asset_type === 'bgm')
  const voices = assets.filter(a => a.asset_type === 'voice')
  const imageAssets = assets.filter(a => ['background', 'character_sprite', 'reference'].includes(a.asset_type))
  const comfyConnected = !!comfyStatus?.server?.connected
  const voiceReady = !!voiceStatus?.runtime_ready
  const voiceStatusColor = voiceReady ? 'green' : voiceStatus?.status === 'ready' ? 'orange' : 'red'
  const voiceStatusText = voiceReady ? '可用' : voiceStatus?.status === 'ready' ? '运行环境待补全' : '模型不完整'
  const uploadAccept = uploadType === 'bgm' || uploadType === 'voice'
    ? '.mp3,.ogg,.wav,.m4a,.flac'
    : '.png,.jpg,.jpeg,.webp'

  useEffect(() => {
    if (!selectedReferenceId && imageAssets.length) {
      setSelectedReferenceId(imageAssets[0].id)
    }
  }, [assets, selectedReferenceId])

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
          accept={uploadAccept}
          showUploadList={false}
          beforeUpload={(file) => { handleUpload(file); return false }}
          disabled={uploading}
          style={{ background: 'rgba(255,255,255,0.5)', borderColor: 'rgba(224, 176, 208, 0.35)', borderRadius: 16 }}
        >
          <p className="ant-upload-drag-icon"><InboxOutlined style={{ color: '#f06292' }} /></p>
          <p className="ant-upload-text" style={{ color: '#4a3048' }}>{uploading ? '上传中...' : '点击或拖放文件到此处'}</p>
          <p className="ant-upload-hint" style={{ color: '#9e8a9b' }}>
            {uploadType === 'bgm' || uploadType === 'voice' ? '支持 MP3 / OGG / WAV 格式' : '支持 PNG / JPG / WebP 格式'}
          </p>
        </Dragger>
      </Card>

      <Card size="small" className="glass-card" style={{ marginBottom: 16 }}>
        <Space direction="vertical" size={12} style={{ width: '100%' }}>
          <Row justify="space-between" align="middle" gutter={[12, 8]}>
            <Col>
              <Space wrap>
                <ExperimentOutlined style={{ color: '#f06292' }} />
                <Text strong style={{ color: '#4a3048' }}>ComfyUI 自动换装</Text>
                <Tag icon={comfyConnected ? <CheckCircleOutlined /> : <WarningOutlined />} color={comfyConnected ? 'green' : comfyLoading && comfyStatus === null ? 'processing' : 'orange'}>
                  {comfyConnected ? '已连接' : comfyLoading && comfyStatus === null ? '启动中...' : '未连接'}
                </Tag>
                <Tag color={comfyStatus?.workflow_exists ? 'blue' : 'default'}>
                  {comfyStatus?.workflow_exists ? '工作流已就绪' : '未找到工作流'}
                </Tag>
                {comfyStatus?.auto_start?.attempted && (
                  <Tag color="purple">自动启动</Tag>
                )}
              </Space>
            </Col>
            <Col>
              <Space>
                <Button size="small" icon={<SyncOutlined />} loading={comfyLoading} onClick={() => loadComfyStatus(true)}>
                  {comfyStatus?.auto_start?.attempted ? '重试' : '刷新'}
                </Button>
                {!comfyConnected && !(comfyLoading && comfyStatus === null) && (
                  <Button size="small" icon={<ThunderboltOutlined />} onClick={async () => {
                    setComfyLoading(true)
                    try {
                      const result = await retryComfyUI(projectId)
                      if (result.server.connected) {
                        message.success('ComfyUI 已连接')
                        await loadComfyStatus()
                      } else {
                        message.info('ComfyUI 启动中，请稍候...')
                        loadComfyStatus(true)
                      }
                    } catch (e: any) {
                      message.error('启动失败：' + (e?.response?.data?.detail || e.message))
                      setComfyLoading(false)
                    }
                  }}>
                    启动 ComfyUI
                  </Button>
                )}
              </Space>
            </Col>
          </Row>

          <Row gutter={[12, 12]}>
            <Col xs={24} md={8}>
              <Text style={{ fontSize: 12, color: '#9e8a9b' }}>参考图</Text>
              <Select
                value={selectedReferenceId || undefined}
                onChange={setSelectedReferenceId}
                placeholder="选择已上传图片"
                options={imageAssets.map(a => ({
                  value: a.id,
                  label: `${a.owner_id || a.id.slice(0, 8)} · ${a.asset_type}`,
                }))}
                style={{ width: '100%', marginTop: 4 }}
              />
            </Col>
            <Col xs={24} md={8}>
              <Text style={{ fontSize: 12, color: '#9e8a9b' }}>角色 ID</Text>
              <Input
                value={characterId}
                onChange={e => setCharacterId(e.target.value)}
                placeholder="char_akari"
                style={{ marginTop: 4 }}
              />
            </Col>
            <Col xs={24} md={8}>
              <Text style={{ fontSize: 12, color: '#9e8a9b' }}>LoRA / Profile</Text>
              <Input
                value={loraName}
                onChange={e => setLoraName(e.target.value)}
                placeholder="akari_lora"
                style={{ marginTop: 4 }}
              />
            </Col>
          </Row>

          <Row gutter={[12, 12]}>
            <Col xs={24} md={8}>
              <Text style={{ fontSize: 12, color: '#9e8a9b' }}>触发词</Text>
              <Input
                value={triggerWord}
                onChange={e => setTriggerWord(e.target.value)}
                placeholder="akari_visual"
                style={{ marginTop: 4 }}
              />
            </Col>
            <Col xs={24} md={16}>
              <Text style={{ fontSize: 12, color: '#9e8a9b' }}>服装形象</Text>
              <Input.TextArea
                value={outfitRequest}
                onChange={e => setOutfitRequest(e.target.value)}
                placeholder="白色连衣裙，浅蓝丝带，轻微微笑"
                rows={1}
                style={{ marginTop: 4, resize: 'none' }}
              />
            </Col>
          </Row>

          <Input.TextArea
            value={extraPrompt}
            onChange={e => setExtraPrompt(e.target.value)}
            placeholder="补充画面要求"
            rows={2}
            style={{ resize: 'none' }}
          />

          <Space wrap>
            <Button icon={<ExperimentOutlined />} loading={loraTraining} onClick={handleTrainLora}>
              登记 LoRA/Profile
            </Button>
            <Button type="primary" icon={<PictureOutlined />} loading={comfyGenerating} onClick={handleComfyGenerate} className="pill-btn">
              生成角色图
            </Button>
          </Space>
        </Space>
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
              key: 'references',
              label: `参考图 (${references.length})`,
              children: (
                <Row gutter={[12, 12]}>
                  {references.map(a => <Col span={6} key={a.id}>{renderAssetCard(a)}</Col>)}
                  {references.length === 0 && <Col span={24}><Text type="secondary">暂无参考图</Text></Col>}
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
            {
              key: 'voice',
              label: `角色语音 (${voices.length})`,
              children: (
                <Space direction="vertical" size={16} style={{ width: '100%' }}>
                  <Card size="small" className="glass-card">
                    <Space direction="vertical" style={{ width: '100%' }}>
                      <Space wrap>
                        <Text strong style={{ color: '#4a3048' }}>VoxCPM 本地模型</Text>
                        <Tag color={voiceStatusColor}>{voiceStatusText}</Tag>
                      </Space>
                      {voiceStatus && (
                        <Text style={{ color: '#9e8a9b', fontSize: 12 }} ellipsis>
                          {voiceStatus.model_dir}
                        </Text>
                      )}
                      {!voiceReady && voiceStatus && (
                        <Alert
                          type={voiceStatus.status === 'ready' ? 'warning' : 'error'}
                          showIcon
                          message={voiceStatus.missing_files.length
                            ? `缺少文件：${voiceStatus.missing_files.join('、')}`
                            : voiceStatus.undersized_files.length
                              ? `疑似未下载完成：${voiceStatus.undersized_files.map(f => f.name).join('、')}`
                              : '运行依赖未就绪'}
                          description={voiceStatus.warnings.join('；') || undefined}
                        />
                      )}
                      {voiceReady && voiceStatus.warnings.length > 0 && (
                        <Alert
                          type="warning"
                          showIcon
                          message="模型可用，但检测到下载残留"
                          description={voiceStatus.warnings.join('；')}
                        />
                      )}
                      <Row gutter={[12, 12]}>
                        {voiceProfiles.map(profile => (
                          <Col span={8} key={profile.id}>
                            <Card size="small" className="solid-card">
                              <Space direction="vertical" size={6} style={{ width: '100%' }}>
                                <Text strong style={{ color: '#4a3048' }}>{profile.name || profile.id}</Text>
                                <Text style={{ color: '#9e8a9b', fontSize: 12 }} ellipsis>
                                  {profile.voice_suggestion || '未设置声线'}
                                </Text>
                                <Button
                                  type="primary"
                                  size="small"
                                  icon={<AudioOutlined />}
                                  disabled={!voiceReady}
                                  loading={voiceGenerating === profile.id}
                                  onClick={() => handleGenerateVoice(profile)}
                                >
                                  生成试听
                                </Button>
                              </Space>
                            </Card>
                          </Col>
                        ))}
                        {voiceProfiles.length === 0 && <Col span={24}><Text type="secondary">请先在核心确认中确认角色设计</Text></Col>}
                      </Row>
                    </Space>
                  </Card>
                  <Row gutter={[12, 12]}>
                    {voices.map(a => <Col span={8} key={a.id}>{renderAssetCard(a)}</Col>)}
                    {voices.length === 0 && <Col span={24}><Text type="secondary">暂无角色语音</Text></Col>}
                  </Row>
                </Space>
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
