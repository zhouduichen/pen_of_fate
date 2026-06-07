import { Outlet, useNavigate, useLocation } from 'react-router-dom'
import { Layout, Menu, Steps, Typography } from 'antd'
import {
  FileTextOutlined,
  CheckCircleOutlined,
  PictureOutlined,
  PlayCircleOutlined,
  ExportOutlined,
  SettingOutlined,
  EditOutlined,
} from '@ant-design/icons'
import { useProjectStore } from '../stores/projectStore'

const { Header, Sider, Content } = Layout
const { Text } = Typography

const STEPS = [
  { key: 'import', label: '导入分析', icon: <FileTextOutlined /> },
  { key: 'confirm', label: '核心确认', icon: <CheckCircleOutlined /> },
  { key: 'assets', label: '素材处理', icon: <PictureOutlined /> },
  { key: 'playtest', label: '试玩编辑', icon: <PlayCircleOutlined /> },
  { key: 'export', label: '导出发布', icon: <ExportOutlined /> },
]

export default function AppLayout() {
  const navigate = useNavigate()
  const location = useLocation()
  const currentStepKey = location.pathname.split('/').pop() || 'import'
  const currentStepIndex = STEPS.findIndex(s => s.key === currentStepKey)
  const projectName = useProjectStore(s => s.currentProjectId) === 'demo-project-001'
    ? '夏日约定的旋律'
    : '未命名项目'

  return (
    <Layout style={{ minHeight: '100vh', background: '#fef6fb' }}>
      {/* ---- Sidebar: Glass panel on rose base ---- */}
      <Sider
        width={220}
        style={{
          background: 'rgba(255, 255, 255, 0.65)',
          backdropFilter: 'blur(12px)',
          WebkitBackdropFilter: 'blur(12px)',
          borderRight: '1px solid rgba(224, 176, 208, 0.35)',
          height: '100vh',
          position: 'sticky',
          top: 0,
          left: 0,
        }}
      >
        {/* Brand */}
        <div style={{ padding: '24px 16px 20px', textAlign: 'center' }}>
          <div style={{
            width: 48, height: 48, borderRadius: 16,
            background: 'linear-gradient(135deg, #f06292, #ec407a)',
            display: 'flex', alignItems: 'center', justifyContent: 'center',
            margin: '0 auto 10px',
            boxShadow: '0 4px 16px rgba(240, 98, 146, 0.3)',
          }}>
            <EditOutlined style={{ color: '#fff', fontSize: 20 }} />
          </div>
          <Text strong style={{ fontSize: 16, color: '#4a3048', display: 'block' }}>缘之笔</Text>
          <div style={{ fontSize: 11, color: '#9e8a9b', marginTop: 2, letterSpacing: '0.05em' }}>Pen of Fate</div>
        </div>

        {/* Step Progress */}
        <div style={{ padding: '0 16px 12px' }}>
          <Steps
            direction="vertical"
            size="small"
            current={currentStepIndex}
            style={{ gap: 0 }}
            items={STEPS.map((s, i) => ({
              title: (
                <span
                  onClick={() => navigate(`/step/${s.key}`)}
                  style={{
                    cursor: 'pointer',
                    color: i === currentStepIndex ? '#f06292' : i < currentStepIndex ? '#f06292' : '#9e8a9b',
                    fontWeight: i === currentStepIndex ? 600 : 400,
                    fontSize: 13,
                  }}
                >
                  {s.label}
                </span>
              ),
              icon: (
                <span style={{
                  color: i === currentStepIndex ? '#f06292' : i < currentStepIndex ? '#f06292' : '#ce93d8',
                  fontSize: 14,
                }}>
                  {s.icon}
                </span>
              ),
              status: i < currentStepIndex ? 'finish' : i === currentStepIndex ? 'process' : 'wait' as any,
            }))}
          />
        </div>

        {/* Nav Menu */}
        <Menu
          mode="inline"
          selectedKeys={[currentStepKey]}
          style={{
            borderRight: 0,
            background: 'transparent',
            padding: '0 8px',
          }}
          items={STEPS.map(s => ({
            key: s.key,
            icon: s.icon,
            label: s.label,
            onClick: () => navigate(`/step/${s.key}`),
          }))}
        />

        {/* Settings — pinned to bottom */}
        <div style={{ position: 'absolute', bottom: 0, left: 0, right: 0, padding: '0 8px 16px' }}>
          <Menu
            mode="inline"
            selectedKeys={[location.pathname === '/settings' ? 'settings' : '']}
            style={{ borderRight: 0, background: 'transparent' }}
            items={[{
              key: 'settings',
              icon: <SettingOutlined />,
              label: 'AI 设置',
              onClick: () => navigate('/settings'),
            }]}
          />
        </div>
      </Sider>

      <Layout style={{ background: '#fef6fb' }}>
        {/* ---- Header: Glass bar ---- */}
        <Header style={{
          background: 'rgba(255, 255, 255, 0.5)',
          backdropFilter: 'blur(8px)',
          WebkitBackdropFilter: 'blur(8px)',
          borderBottom: '1px solid rgba(224, 176, 208, 0.35)',
          padding: '0 24px',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'space-between',
          height: 56,
          position: 'sticky',
          top: 0,
          zIndex: 10,
        }}>
          <Text style={{ color: '#4a3048', fontWeight: 600, fontSize: 15 }}>{projectName}</Text>
          <Text style={{ color: '#9e8a9b', fontSize: 13 }}>
            <span style={{ color: '#f06292', fontWeight: 600 }}>{currentStepIndex + 1}</span>
            <span style={{ color: '#ce93d8' }}> / 5</span>
            <span style={{ marginLeft: 8 }}>{STEPS[currentStepIndex]?.label}</span>
          </Text>
        </Header>

        {/* ---- Main Content ---- */}
        <Content style={{ padding: 24, overflow: 'auto' }}>
          <Outlet />
        </Content>
      </Layout>
    </Layout>
  )
}
