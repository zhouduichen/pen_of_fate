/**
 * Pen of Fate Design Tokens
 * Derived from DESIGN.md — "The Glass Atelier"
 */
export const colors = {
  surfaceBase: '#fef6fb',
  surfaceElevated: '#ffffff',
  surfaceGlass: 'rgba(255, 255, 255, 0.65)',
  primary: '#f06292',
  primaryDeep: '#ec407a',
  primarySoft: '#f8bbd0',
  secondary: '#ce93d8',
  accentGold: '#ffb74d',
  goldHalo: 'rgba(255, 183, 77, 0.2)',
  textPrimary: '#4a3048',
  textSecondary: '#9e8a9b',
  textOnPrimary: '#ffffff',
  borderLight: 'rgba(224, 176, 208, 0.35)',
  borderGlass: 'rgba(255, 255, 255, 0.5)',
  success: '#66bb6a',
  warning: '#ffa726',
  error: '#ef5350',
  // Shadow base (warm pink undertone — never cool gray)
  shadowBase: 'rgba(160, 80, 140, 0.08)',
  shadowElevated: 'rgba(160, 80, 140, 0.12)',
  shadowModal: 'rgba(160, 80, 140, 0.18)',
}

export const rounded = {
  sm: '6px',
  md: '12px',
  lg: '16px',
  xl: '24px',
}

export const spacing = {
  xs: '4px',
  sm: '8px',
  md: '16px',
  lg: '24px',
  xl: '32px',
}

export const typography = {
  heading: { fontSize: 22, fontWeight: 700, lineHeight: 1.3, letterSpacing: '0.02em' },
  title: { fontSize: 16, fontWeight: 600, lineHeight: 1.4 },
  body: { fontSize: 14, fontWeight: 400, lineHeight: 1.7, letterSpacing: '0.02em' },
  label: { fontSize: 13, fontWeight: 500, lineHeight: 1.4, letterSpacing: '0.03em' },
  small: { fontSize: 12, fontWeight: 400, lineHeight: 1.4 },
}

export const elevation = {
  card: `0 2px 12px ${colors.shadowBase}`,
  elevated: `0 4px 20px ${colors.shadowElevated}`,
  modal: `0 8px 32px ${colors.shadowModal}`,
}

/** Ant Design theme overrides */
export const antdTheme = {
  token: {
    colorPrimary: colors.primary,
    colorPrimaryHover: colors.primaryDeep,
    colorPrimaryActive: colors.primaryDeep,
    colorPrimaryBg: colors.primarySoft,
    colorPrimaryBorder: colors.primary,
    colorSuccess: colors.success,
    colorWarning: colors.warning,
    colorError: colors.error,
    colorTextBase: colors.textPrimary,
    colorTextSecondary: colors.textSecondary,
    colorBgBase: colors.surfaceBase,
    colorBgContainer: colors.surfaceElevated,
    colorBorder: colors.borderLight,
    colorBorderSecondary: colors.borderLight,
    borderRadius: 12,
    borderRadiusLG: 16,
    borderRadiusOuter: 24,
    fontFamily: "-apple-system, BlinkMacSystemFont, 'Microsoft YaHei', 'Noto Sans SC', sans-serif",
    fontSize: 14,
    boxShadow: elevation.card,
    boxShadowSecondary: elevation.elevated,
    colorPrimaryShadow: 'rgba(240, 98, 146, 0.3)',
    colorBgLayout: colors.surfaceBase,
    colorBgElevated: colors.surfaceElevated,
    colorBgSpotlight: 'rgba(240, 98, 146, 0.08)',
    colorLink: colors.primary,
    colorLinkHover: colors.primaryDeep,
    controlOutline: 'rgba(240, 98, 146, 0.15)',
    colorSplit: colors.borderLight,
  },
  components: {
    Button: {
      borderRadius: 24,
      borderRadiusLG: 24,
      borderRadiusSM: 24,
      controlHeight: 36,
      controlHeightLG: 44,
      primaryShadow: `0 4px 16px ${colors.primary}4D`,
      fontWeight: 500,
    },
    Card: {
      borderRadius: 16,
      borderRadiusLG: 16,
      paddingLG: 24,
      colorBorderSecondary: colors.borderLight,
    },
    Input: {
      borderRadius: 12,
      controlHeight: 40,
      colorBgContainer: colors.surfaceGlass,
      activeShadow: `0 0 0 3px ${colors.primary}26`,
    },
    Select: {
      borderRadius: 12,
      controlHeight: 40,
      colorBgContainer: colors.surfaceGlass,
    },
    Menu: {
      borderRadius: 8,
      itemBorderRadius: 8,
      colorItemBgHover: 'rgba(240, 98, 146, 0.05)',
      colorItemBgSelected: 'rgba(240, 98, 146, 0.1)',
      colorItemText: colors.textSecondary,
      colorItemTextHover: colors.textPrimary,
      colorItemTextSelected: colors.primary,
      colorGroupTitleColor: colors.textSecondary,
    },
    Steps: {
      colorText: colors.textSecondary,
      colorPrimary: colors.primary,
      colorTextDescription: colors.textSecondary,
    },
    Tabs: {
      borderRadius: 12,
      colorPrimary: colors.primary,
      colorBgContainer: 'transparent',
    },
    Tag: {
      borderRadius: 6,
    },
    Table: {
      borderRadius: 16,
      colorBgContainer: colors.surfaceGlass,
      headerBg: 'rgba(240, 98, 146, 0.06)',
    },
    Modal: {
      borderRadius: 16,
      borderRadiusLG: 16,
      colorBgContainer: colors.surfaceGlass,
    },
    Upload: {
      borderRadius: 16,
    },
    Tooltip: {
      borderRadius: 8,
    },
    Notification: {
      borderRadius: 16,
    },
    Message: {
      borderRadius: 12,
    },
  },
}
