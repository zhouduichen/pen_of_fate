import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { Card, Button, Typography, Input, Upload, message, Steps, Space } from 'antd'
import { UploadOutlined, FileTextOutlined, RightOutlined } from '@ant-design/icons'
import { useProjectStore } from '../stores/projectStore'
import { importSource } from '../api'

const { TextArea } = Input
const { Title, Text } = Typography

export default function ImportAnalysis() {
  const navigate = useNavigate()
  const projectId = useProjectStore(s => s.currentProjectId)!
  const [text, setText] = useState('')
  const [loading, setLoading] = useState(false)
  const [done, setDone] = useState(false)

  const handleImport = async () => {
    if (!text.trim()) {
      message.warning('请输入小说内容或大纲')
      return
    }
    setLoading(true)
    try {
      const result = await importSource(projectId, text, '夏日约定的旋律')
      message.success(`分析完成，生成了 ${result.candidates_count} 项候选`)
      setDone(true)
    } catch (e: any) {
      message.error('导入失败：' + (e?.response?.data?.detail || e.message))
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="page-container">
      <Title level={3} className="page-title">第一步：导入分析</Title>
      <Text className="page-subtitle">
        上传你的小说、剧本或大纲，系统将自动分析并生成剧情、角色和场景候选。
      </Text>

      <Steps
        size="small"
        current={done ? 3 : loading ? 2 : 0}
        style={{ marginBottom: 24 }}
        items={[
          { title: '输入文本', icon: <FileTextOutlined /> },
          { title: '开始分析' },
          { title: '分析中...' },
          { title: '完成', icon: <FileTextOutlined /> },
        ]}
      />

      <Card className="glass-card" style={{ marginBottom: 16 }}>
        <div style={{ marginBottom: 12 }}>
          <Upload beforeUpload={() => false} accept=".txt,.md" showUploadList={false}>
            <Button className="pill-btn" icon={<UploadOutlined />}>上传 txt / md 文件</Button>
          </Upload>
          <Text style={{ marginLeft: 12, color: '#9e8a9b' }}>或直接粘贴内容</Text>
        </div>
        <TextArea
          rows={12}
          placeholder="在此粘贴小说、剧本或大纲内容……&#10;&#10;示例：春日的阳光洒进教室，林夏坐在窗边..."
          value={text}
          onChange={e => setText(e.target.value)}
          disabled={loading}
          className="glass-input"
        />
        <div style={{ marginTop: 16, textAlign: 'right' }}>
          <Space>
            {done && (
              <Button
                onClick={() => navigate('/step/confirm')}
                type="primary"
                icon={<RightOutlined />}
                className="pill-btn"
              >
                进入核心确认
              </Button>
            )}
            <Button
              onClick={handleImport}
              type={done ? 'default' : 'primary'}
              loading={loading}
              className="pill-btn"
            >
              {loading ? '分析中...' : done ? '重新分析' : '开始分析'}
            </Button>
          </Space>
        </div>
      </Card>

      {done && (
        <Card className="solid-card" style={{ border: '1px solid #f06292', background: 'rgba(240, 98, 146, 0.04)' }}>
          <Text strong style={{ color: '#f06292' }}>分析完成</Text>
          <Text style={{ display: 'block', margin: '8px 0', color: '#4a3048' }}>
            系统已从文本中提取出剧情结构、角色和场景信息，请进入「核心确认」环节进行审核和微调。
          </Text>
          <Button
            type="primary"
            onClick={() => navigate('/step/confirm')}
            icon={<RightOutlined />}
            className="pill-btn"
          >
            进入核心确认
          </Button>
        </Card>
      )}
    </div>
  )
}
