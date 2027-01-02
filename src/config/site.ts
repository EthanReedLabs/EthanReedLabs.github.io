export type Lang = 'en' | 'zh';

export const SITE_URL = (import.meta.env.SITE || 'https://ethanreedlabs.github.io').replace(/\/$/, '');
export const BRAND_NAME = 'EthanReedLabs';
export const GITHUB_URL = 'https://github.com/EthanReedLabs';

export interface SiteLocaleMeta {
  htmlLang: string;
  title: string;
  tagline: string;
  description: string;
  mastheadEyebrow: string;
  mastheadTitle: string;
  mastheadIntro: string;
  seriesKicker: string;
  seriesTitle: string;
  seriesDescription: string;
  articlesHeading: string;
  emptyStateTitle: string;
  emptyStateBody: string;
  navHome: string;
  navSeries: string;
  navGithub: string;
  githubAria: string;
  langSwitchLabel: string;
  langSwitchAria: string;
  readEssay: string;
  partLabel: (order: number, total?: number) => string;
  readingTimeLabel: (minutes: number) => string;
  tocTitle: string;
  tocMobileToggle: string;
  previousPart: string;
  nextPart: string;
  seriesIndexLabel: string;
  backToHome: string;
  copyLabel: string;
  copiedLabel: string;
  zoomHint: string;
  lightboxCloseLabel: string;
  footerColophon: string;
  footerAllRights: string;
}

export const SITE_META: Record<Lang, SiteLocaleMeta> = {
  en: {
    htmlLang: 'en',
    title: 'EthanReedLabs — Engineering Notes on AI Agents & Deterministic Systems',
    tagline: 'Engineering notes on AI agent governance, microkernel workflows, and deterministic operations.',
    description:
      'Bilingual technical publication by EthanReedLabs covering AI agent architecture, governance invariants, and production reliability.',
    mastheadEyebrow: 'ENGINEERING PUBLICATION · EN / ZH',
    mastheadTitle: 'Deterministic Systems for Autonomous Agents',
    mastheadIntro:
      'Long-form architecture notes, whiteboard diagrams, and field-tested engineering patterns for running AI coding plugins and operational bots in production.',
    seriesKicker: 'FEATURED 11-PART SERIES',
    seriesTitle: 'Sulde & Operational Bot Architecture',
    seriesDescription:
      'From three-plane governance and FTS5 retrieval to soul-microkernel role separation, anti-burn operations, Pareto A/B gates, denoised FinOps ledgers, shift-left boundary restraint with AST-verified comment governance, five domain-agnostic verification rulers with zero-anchored dual blind audits, the L3-to-L4 self-compiling engineering OS empirical before-and-after study, and T0-T3 tiered gates with versioned quality ledgers, honest NO-GO stops, and tri-state memory admission: a complete eleven-part engineering walkthrough.',
    articlesHeading: 'Published Essays',
    emptyStateTitle: 'Essays are being prepared',
    emptyStateBody: 'Content files have not been synced into src/content/posts yet.',
    navHome: 'Index',
    navSeries: 'Series',
    navGithub: 'GitHub',
    githubAria: 'EthanReedLabs on GitHub (opens in a new tab)',
    langSwitchLabel: '中文',
    langSwitchAria: 'Switch language to Simplified Chinese',
    readEssay: 'Read essay',
    partLabel: (order, total) => (total ? `Part ${order} of ${total}` : `Part ${String(order).padStart(2, '0')}`),
    readingTimeLabel: (minutes) => `${minutes} min read`,
    tocTitle: 'On this page',
    tocMobileToggle: 'Table of contents',
    previousPart: 'Previous in series',
    nextPart: 'Next in series',
    seriesIndexLabel: 'Series index',
    backToHome: 'All essays',
    copyLabel: 'Copy',
    copiedLabel: 'Copied',
    zoomHint: 'Click diagram to inspect full resolution',
    lightboxCloseLabel: 'Close full-resolution preview',
    footerColophon: 'Static editorial build · Offline typography · Zero trackers.',
    footerAllRights: 'EthanReedLabs',
  },
  zh: {
    htmlLang: 'zh-CN',
    title: 'EthanReedLabs — AI 智能体架构与确定性工程专栏',
    tagline: '记录 AI 智能体治理、微内核编排与确定性运维实践的双语工程专栏。',
    description:
      'EthanReedLabs 中英双语技术专栏，聚焦 AI 编程插件演进、治理不变量、微内核角色隔离与防烧钱确定性运维架构。',
    mastheadEyebrow: '双语工程专栏 · EN / ZH',
    mastheadTitle: '构建确定性的 AI 智能体工程系统',
    mastheadIntro:
      '以长文架构剖析与手绘白板图谱，拆解生产环境中 AI 编程插件与运维机器人的演进路径、治理边界与可靠性设计。',
    seriesKicker: '精选十一篇深度专题',
    seriesTitle: 'Sulde 插件与运维 Bot 架构演进',
    seriesDescription:
      '从三平面架构、FTS5 低延迟检索与治理层升级，到 Soul 微内核、防烧钱运维、帕累托 A/B 门禁、四层去噪 FinOps 账本、左移硬拦截反思与防注释六边界收敛、零领域经验五把硬尺子与零锚定双异构盲审、从 L3 控制系统迈向 L4 自编译工程操作系统的 5.5 天实证对照，以及 T0–T3 分级门禁、版本化质量台账、诚实 NO-GO 底线与三态记忆准入实践——完整十一篇工程实录。',
    articlesHeading: '全部文章',
    emptyStateTitle: '文章同步准备中',
    emptyStateBody: '当前尚未在 src/content/posts 同步文章内容。',
    navHome: '首页',
    navSeries: '系列专题',
    navGithub: 'GitHub',
    githubAria: '访问 EthanReedLabs 的 GitHub 主页（新窗口打开）',
    langSwitchLabel: 'English',
    langSwitchAria: '切换至英文版',
    readEssay: '阅读全文',
    partLabel: (order, total) => (total ? `第 ${order} / ${total} 篇` : `第 ${String(order).padStart(2, '0')} 篇`),
    readingTimeLabel: (minutes) => `约 ${minutes} 分钟阅读`,
    tocTitle: '本文目录',
    tocMobileToggle: '展开本文目录',
    previousPart: '上一篇',
    nextPart: '下一篇',
    seriesIndexLabel: '系列导航',
    backToHome: '返回专栏首页',
    copyLabel: '复制',
    copiedLabel: '已复制',
    zoomHint: '点击图示查看大图',
    lightboxCloseLabel: '关闭大图预览',
    footerColophon: '纯静态构建 · 离线排版栈 · 零追踪器。',
    footerAllRights: 'EthanReedLabs',
  },
};

export const SERIES_REGISTRY: Record<
  string,
  {
    enTitle: string;
    zhTitle: string;
    totalParts: number;
  }
> = {
  'sulde-architecture': {
    enTitle: 'Sulde & Operational Bot Architecture',
    zhTitle: 'Sulde 插件与运维 Bot 架构演进',
    totalParts: 11,
  },
};
