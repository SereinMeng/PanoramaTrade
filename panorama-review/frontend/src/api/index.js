import axios from 'axios'

const api = axios.create({
  baseURL: '/api',
  timeout: 15000,
})

// 板块1: 市场情绪
export const marketAPI = {
  getLatest: () => api.get('/market/latest'),
  getHistory: (days = 7) => api.get('/market/history', { params: { days } }),
  getProfitLossScore: () => api.get('/market/profit-loss-score'),
  getSummaryCards: () => api.get('/market/summary-cards'),
}

// 板块2: 连板梯队
export const boardAPI = {
  getHierarchy: (date) => api.get('/board/hierarchy', { params: { date } }),
  getDetail: (stockCode, date) => api.get(`/board/detail/${stockCode}`, { params: { date } }),
  filter: (params) => api.get('/board/filter', { params }),
  getStatistics: (date) => api.get('/board/statistics', { params: { date } }),
}

// 板块3: 炸板复盘
export const brokenAPI = {
  getList: (params) => api.get('/broken/list', { params }),
  getSectorBreakdown: (date) => api.get('/broken/sector-breakdown', { params: { date } }),
  getCommonFeatures: (date) => api.get('/broken/common-features', { params: { date } }),
}

// 板块4: 题材轮动
export const sectorAPI = {
  getList: () => api.get('/sector/list'),
  getThemes: (themeType) => api.get('/sector/themes', { params: { theme_type: themeType } }),
  getMainThemes: () => api.get('/sector/main-themes'),
  getTimeline: (sectorName) => api.get('/sector/timeline', { params: { sector_name: sectorName } }),
  getTrend: (sectorName) => api.get(`/sector/trend/${encodeURIComponent(sectorName)}`),
  getRanking: () => api.get('/sector/ranking'),
}

// 板块5: 龙虎榜
export const dragonTigerAPI = {
  getRecords: (tradeDate) => api.get('/dragon-tiger/records', { params: { trade_date: tradeDate } }),
  getStockDetail: (stockCode, tradeDate) => api.get(`/dragon-tiger/stock/${stockCode}`, { params: { trade_date: tradeDate } }),
  getSeatRanking: (seatType, tradeDate) => api.get('/dragon-tiger/seat-ranking', { params: { seat_type: seatType, trade_date: tradeDate } }),
  getThemeStatistics: (tradeDate) => api.get('/dragon-tiger/theme-statistics', { params: { trade_date: tradeDate } }),
  getJointBuy: (tradeDate) => api.get('/dragon-tiger/joint-buy', { params: { trade_date: tradeDate } }),
  getCapitalFlow: (tradeDate) => api.get('/dragon-tiger/capital-flow', { params: { trade_date: tradeDate } }),
}

// 板块6: 自定义模板
export const templateAPI = {
  getOptions: () => api.get('/template/options'),
  getDefault: () => api.get('/template/default'),
  getList: () => api.get('/template/list'),
  get: (name) => api.get(`/template/${encodeURIComponent(name)}`),
  save: (data) => api.post('/template/save', data),
  delete: (name) => api.delete(`/template/${encodeURIComponent(name)}`),
  apply: (name) => api.post(`/template/apply/${encodeURIComponent(name)}`),
}

// 采集管理
export const collectorAPI = {
  getStatus: () => api.get('/collector/status'),
  runMarketMood: () => api.post('/collector/run/market-mood'),
  runStockSync: () => api.post('/collector/run/stock-sync'),
  runBrokenCalc: () => api.post('/collector/run/broken-calc'),
  runSectorRotation: () => api.post('/collector/run/sector-rotation'),
  runDailyAll: () => api.post('/collector/run/daily-all'),
}

// 交易复盘
export const tradingAPI = {
  getRecords: (params) => api.get('/trading/records', { params }),
  getBoardStats: (start, end) => api.get('/trading/board-stats', { params: { start_date: start, end_date: end } }),
}

// 首页聚合
export const dashboardAPI = {
  getData: () => api.get('/dashboard'),
}

export default api
