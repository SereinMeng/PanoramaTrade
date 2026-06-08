<template>
  <div class="market-mood">
    <!-- 核心指标卡片 -->
    <el-row :gutter="16">
      <el-col :span="4" v-for="card in cards" :key="card.title">
        <el-card shadow="hover" class="stat-card">
          <div class="stat-title">{{ card.title }}</div>
          <div class="stat-value" :style="{ color: card.color }">{{ card.value }}</div>
          <div class="stat-unit">{{ card.unit }}</div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 赚钱效应评分 -->
    <el-row :gutter="16" style="margin-top: 20px">
      <el-col :span="12">
        <el-card shadow="hover">
          <template #header>💰 赚钱效应 / 亏钱效应量化评分</template>
          <div class="profit-score">
            <div class="score-big" :class="scoreClass">{{ scoreData.score || 0 }}</div>
            <div class="score-label">{{ scoreData.level }}</div>
            <div class="score-desc">{{ scoreData.description }}</div>
            <el-divider />
            <el-row :gutter="12">
              <el-col :span="8" v-for="item in scoreDetails" :key="item.label">
                <div class="detail-item">
                  <div class="detail-value">{{ item.value }}</div>
                  <div class="detail-label">{{ item.label }}</div>
                </div>
              </el-col>
            </el-row>
          </div>
        </el-card>
      </el-col>

      <el-col :span="12">
        <el-card shadow="hover">
          <template #header>📊 市场情绪历史走势 (近7日)</template>
          <div ref="chartRef" style="height: 320px"></div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 详细指标表格 -->
    <el-card shadow="hover" style="margin-top: 20px">
      <template #header>📋 最新市场指标详情</template>
      <el-descriptions :column="3" border v-if="latestData">
        <el-descriptions-item label="采集时间">{{ latestData.datetime || '-' }}</el-descriptions-item>
        <el-descriptions-item label="涨停家数">
          <el-tag type="danger">{{ latestData.limit_up_count || 0 }}</el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="跌停家数">
          <el-tag type="info">{{ latestData.limit_down_count || 0 }}</el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="上涨家数">{{ latestData.rise_count || 0 }}</el-descriptions-item>
        <el-descriptions-item label="下跌家数">{{ latestData.fall_count || 0 }}</el-descriptions-item>
        <el-descriptions-item label="炸板率">
          <el-tag :type="(latestData.limit_up_broken_ratio || 0) > 0.3 ? 'warning' : 'success'">
            {{ ((latestData.limit_up_broken_ratio || 0) * 100).toFixed(1) }}%
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="连板晋级率">{{ ((latestData.consecutive_promotion_rate || 0) * 100).toFixed(1) }}%</el-descriptions-item>
        <el-descriptions-item label="昨日涨停平均溢价">{{ (latestData.yesterday_limit_up_avg_premium || 0).toFixed(1) }}%</el-descriptions-item>
        <el-descriptions-item label="昨日炸板平均跌幅">{{ (latestData.yesterday_broken_avg_drop || 0).toFixed(1) }}%</el-descriptions-item>
      </el-descriptions>
    </el-card>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, nextTick } from 'vue'
import { marketAPI } from '../api'
import * as echarts from 'echarts'

const cards = ref([])
const scoreData = ref({})
const latestData = ref(null)
const chartRef = ref(null)

const scoreClass = computed(() => {
  const s = scoreData.value.score || 0
  if (s >= 60) return 'score-strong-bull'
  if (s >= 30) return 'score-bull'
  if (s >= -30) return 'score-neutral'
  if (s >= -60) return 'score-bear'
  return 'score-strong-bear'
})

const scoreDetails = computed(() => {
  const d = scoreData.value.details || {}
  return [
    { label: '涨停家数', value: d.limit_up_count || 0 },
    { label: '跌停家数', value: d.limit_down_count || 0 },
    { label: '炸板率', value: ((d.broken_ratio || 0) * 100).toFixed(1) + '%' },
    { label: '晋级率', value: ((d.consecutive_promotion_rate || 0) * 100).toFixed(1) + '%' },
    { label: '昨日溢价', value: (d.yesterday_premium || 0).toFixed(1) + '%' },
  ]
})

onMounted(async () => {
  try {
    const [cardsRes, scoreRes, historyRes] = await Promise.all([
      marketAPI.getSummaryCards(),
      marketAPI.getProfitLossScore(),
      marketAPI.getHistory(7),
    ])
    cards.value = cardsRes.data.data || []
    scoreData.value = scoreRes.data.data || {}

    const history = historyRes.data.data || []
    if (history.length > 0) latestData.value = history[history.length - 1]

    await nextTick()
    renderChart(history)
  } catch (e) {
    console.error('加载市场情绪数据失败:', e)
  }
})

function renderChart(history) {
  if (!chartRef.value) return
  const chart = echarts.init(chartRef.value)

  const timestamps = history.map(h => {
    const d = new Date(h.datetime)
    return d.getHours().toString().padStart(2,'0') + ':' + d.getMinutes().toString().padStart(2,'0')
  })
  const dates = history.map(h => h.datetime?.split('T')[0] || '')

  chart.setOption({
    tooltip: { trigger: 'axis' },
    legend: { data: ['涨停数', '赚钱效应评分', '炸板率'] },
    xAxis: { type: 'category', data: history.map((h, i) => dates[i] + '\n' + timestamps[i]), axisLabel: { fontSize: 10 } },
    yAxis: [
      { type: 'value', name: '数量' },
      { type: 'value', name: '评分/比率', axisLabel: { formatter: '{value}' } }
    ],
    series: [
      {
        name: '涨停数', type: 'line', data: history.map(h => h.limit_up_count || 0),
        smooth: true, itemStyle: { color: '#f56c6c' }
      },
      {
        name: '赚钱效应评分', type: 'line', yAxisIndex: 1,
        data: history.map(h => h.profit_loss_score || 0),
        smooth: true, itemStyle: { color: '#67c23a' }
      },
      {
        name: '炸板率', type: 'line', yAxisIndex: 1,
        data: history.map(h => (h.limit_up_broken_ratio || 0) * 100),
        smooth: true, itemStyle: { color: '#e6a23c' }
      },
    ],
    grid: { left: 50, right: 60, top: 30, bottom: 50 },
  })

  window.addEventListener('resize', () => chart.resize())
}
</script>

<style scoped>
.stat-card { text-align: center; }
.stat-title { font-size: 13px; color: #909399; }
.stat-value { font-size: 30px; font-weight: bold; margin: 8px 0; }
.stat-unit { font-size: 12px; color: #c0c4cc; }

.profit-score { text-align: center; }
.score-big { font-size: 64px; font-weight: bold; }
.score-strong-bull { color: #e53935; }
.score-bull { color: #f56c6c; }
.score-neutral { color: #909399; }
.score-bear { color: #67c23a; }
.score-strong-bear { color: #2e7d32; }
.score-label { font-size: 20px; font-weight: bold; margin-top: 8px; }
.score-desc { font-size: 14px; color: #909399; margin-top: 4px; }

.detail-item { text-align: center; padding: 8px; }
.detail-value { font-size: 20px; font-weight: bold; color: #303133; }
.detail-label { font-size: 12px; color: #909399; margin-top: 4px; }
</style>
