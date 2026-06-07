import { useState, useEffect } from 'react'
import {
  Card, Button, Typography, Space, Input, Select, message, Table, Tag, Popconfirm,
} from 'antd'
import {
  SettingOutlined, PlusOutlined, DeleteOutlined, CheckCircleOutlined,
} from '@ant-design/icons'
import { useProjectStore } from '../stores/projectStore'
import { getAIConfigs, createAIConfig, deleteAIConfig } from '../api'
import type { AIConfig } from '../types'

const { Title, Text } = Typography

const PROVIDERS = [
  { value: 'deepseek', label: 'DeepSeek', apiBase: 'https://api.deepseek.com', model: 'deepseek-chat' },
  { value: 'qwen', label: '通义千问', apiBase: 'https://dashscope.aliyuncs.com/compatible-mode/v1', model: 'qwen-plus' },
  { value: 'openai', label: 'OpenAI', apiBase: 'https://api.openai.com/v1', model: 'gpt-4o-mini' },
  { value: 'custom', label: '自定义 (兼容 OpenAI)', apiBase: '', model: '' },
]

export default function Settings() {
  const projectId = useProjectStore(s => s.currentProjectId)!
  const [configs, setConfigs] = useState<AIConfig[]>([])
  const [loading, setLoading] = useState(false)
  const [saving, setSaving] = useState(false)
  const [provider, setProvider] = useState('deepseek')
  const [apiKey, setApiKey] = useState('')
  const [apiBase, setApiBase] = useState('')
  const [modelName, setModelName] = useState('')

  const handleProviderChange = (value: string) => {
    setProvider(value)
    const p = PROVIDERS.find(x => x.value === value)
    if (p) {
      setApiBase(p.apiBase)
      setModelName(p.model)
    }
  }

  const loadConfigs = async () => {
    setLoading(true)
    try {
      const data = await getAIConfigs(projectId)
      setConfigs(data)
    } catch {
      // ignore
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    loadConfigs()
  }, [projectId])

  const activeConfig = configs.find(c => c.is_active === 'active')

  const handleSave = async () => {
    if (!apiKey.trim()) {
      message.warning('请输入 API Key')
      return
    }
    setSaving(true)
    try {
      await createAIConfig(projectId, {
        provider,
        api_key: apiKey.trim(),
        api_base: apiBase.trim() || undefined,
        model_name: modelName.trim() || undefined,
      })
      message.success('AI 配置已保存')
      setApiKey('')
      setApiBase('')
      setModelName('')
      await loadConfigs()
    } catch (e: any) {
      message.error('保存失败：' + (e?.response?.data?.detail || e.message))
    } finally {
      setSaving(false)
    }
  }

  const handleDelete = async (configId: string) => {
    try {
      await deleteAIConfig(projectId, configId)
      message.success('配置已删除')
      await loadConfigs()
    } catch (e: any) {
      message.error('删除失败：' + (e?.response?.data?.detail || e.message))
    }
  }

  const columns = [
    {
      title: '提供商', dataIndex: 'provider', key: 'provider', width: 120,
      render: (v: string) => {
        const p = PROVIDERS.find(x => x.value === v)
        return p?.label || v
      },
    },
    { title: '模型', dataIndex: 'model_name', key: 'model_name', width: 160 },
    {
      title: 'API Base', dataIndex: 'api_base', key: 'api_base',
      render: (v: string) => v || <Text type="secondary">默认</Text>,
    },
    {
      title: '状态', dataIndex: 'is_active', key: 'is_active', width: 100,
      render: (v: string) => (
        <Tag color={v === 'active' ? 'pink' : 'default'}>
          {v === 'active' ? '使用中' : '未激活'}
        </Tag>
      ),
    },
    {
      title: '创建时间', dataIndex: 'created_at', key: 'created_at', width: 170,
      render: (v: string) => v ? new Date(v).toLocaleString() : '',
    },
    {
      title: '操作', key: 'actions', width: 80,
      render: (_: any, record: AIConfig) => (
        <Popconfirm title="确定删除此配置？" onConfirm={() => handleDelete(record.id)}>
          <Button type="link" danger icon={<DeleteOutlined />} size="small" />
        </Popconfirm>
      ),
    },
  ]

  return (
    <div className="page-container">
      <Title level={3} className="page-title">
        <SettingOutlined style={{ marginRight: 8, color: '#f06292' }} />
        AI 模型设置
      </Title>
      <Text className="page-subtitle">
        配置 AI 提供商以使用真实模型生成内容，未配置时将使用内置模拟数据。
      </Text>

      {/* Active status */}
      {activeConfig && (
        <Card size="small" className="solid-card" style={{ marginBottom: 16, border: '1px solid #f06292', background: 'rgba(240, 98, 146, 0.04)' }}>
          <Space>
            <CheckCircleOutlined style={{ color: '#f06292' }} />
            <Text style={{ color: '#4a3048' }}>当前使用：{PROVIDERS.find(p => p.value === activeConfig.provider)?.label || activeConfig.provider}</Text>
            {activeConfig.model_name && <Tag color="pink">{activeConfig.model_name}</Tag>}
          </Space>
        </Card>
      )}

      {/* Add config form */}
      <Card className="glass-card" title={<span style={{ color: '#4a3048' }}>添加配置</span>} style={{ marginBottom: 16 }}>
        <Space direction="vertical" style={{ width: '100%' }} size="middle">
          <div>
            <Text style={{ display: 'block', marginBottom: 4, color: '#4a3048' }}>AI 提供商</Text>
            <Select
              value={provider}
              onChange={handleProviderChange}
              options={PROVIDERS}
              style={{ width: 280 }}
            />
          </div>
          <div>
            <Text style={{ display: 'block', marginBottom: 4, color: '#4a3048' }}>API Key</Text>
            <Input.Password
              value={apiKey}
              onChange={e => setApiKey(e.target.value)}
              placeholder="sk-..."
              style={{ maxWidth: 400 }}
            />
          </div>
          <div>
            <Text style={{ display: 'block', marginBottom: 4, color: '#4a3048' }}>API Base URL（可选）</Text>
            <Input
              value={apiBase}
              onChange={e => setApiBase(e.target.value)}
              placeholder="https://api.openai.com/v1"
              style={{ maxWidth: 400 }}
            />
          </div>
          <div>
            <Text style={{ display: 'block', marginBottom: 4, color: '#4a3048' }}>模型名称（可选）</Text>
            <Input
              value={modelName}
              onChange={e => setModelName(e.target.value)}
              placeholder="gpt-4o-mini"
              style={{ maxWidth: 280 }}
            />
          </div>
          <Button type="primary" icon={<PlusOutlined />} onClick={handleSave} loading={saving} className="pill-btn">
            保存配置
          </Button>
        </Space>
      </Card>

      {/* Config list */}
      <Card className="glass-card" title={<span style={{ color: '#4a3048' }}>已保存的配置</span>}>
        <Table
          dataSource={configs}
          columns={columns}
          rowKey="id"
          loading={loading}
          pagination={false}
          size="small"
          locale={{ emptyText: '暂无配置' }}
        />
      </Card>
    </div>
  )
}
