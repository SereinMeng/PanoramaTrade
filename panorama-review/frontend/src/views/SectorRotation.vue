<template>
  <div class="sector-rotation">
    <el-row :gutter="16">
      <!-- 题材列表 -->
      <el-col :span="16">
        <el-card shadow="hover">
          <template #header>
            <span>🏆 题材排行榜</span>
            <el-radio-group v-model="themeFilter" size="small" style="margin-left: 16px">
              <el-radio-button label="all">全部</el-radio-button>
              <el-radio-button label="主线">主线</el-radio-button>
              <el-radio-button label="支线">支线</el-radio-button>
              <el-radio-button label="轮动">轮动</el-radio-button>
            </el-radio-group>
          </template>
          <el-table :data="filteredSectors" stripe size="small" max-height="500">
            <el-table-column type="index" label="排名" width="60" />
            <el-table-column prop="sector_name" label="题材名称" width="140" />
            <el-table-column prop="theme_type" label="类型" width="80">
              <template #default="{ row }">
                <el-tag :type="themeType(row.theme_type)" size="small">{{ row.theme_type }}</el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="limit_up_count" label="涨停家数" width="100" sortable />
            <el-table-column prop="board_height" label="最高连板" width="100" />
            <el-table-column label="龙头股" min-width="180">
              <template #default="{ row }">
                <el-tag v-for="s in (row.leading_stocks || []).slice(0, 3)" :key="s.code || s.stock_code"
                        size="small" style="margin-right: 4px">
                  {{ s.name || s.stock_name }}
                </el-tag>
                <span v-if="!row.leading_stocks?.length" style="color:#ccc">-</span>
              </template>
            </el-table-column>
            <el-table-column label="资金净流向" width="110">
              <template #default="{ row }">
                <span :style="{ color: (row.net_capital_flow || 0) > 0 ? '#f56c6c' : '#67c23a' }">
                  {{ ((row.net_capital_flow || 0) / 10000).toFixed(1) }}亿
                </span>
              </template>
            </el-table-column>
            <el-table-column prop="trend" label="趋势" width="70">
              <template #default="{ row }">
                <el-tag :type="trendTag(row.trend)" size="small">{{ row.trend }}</el-tag>
              </template>
            </el-table-column>
            <el-table-column label="操作" width="80">
              <template #default="{ row }">
                <el-button size="small" type="primary" link @click="showDetail(row)">详情</el-button>
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-col>

      <!-- 涨停时间轴 -->
      <el-col :span="8">
        <el-card shadow="hover">
          <template #header>⏱️ 题材涨停时间轴</template>
          <div ref="timelineRef" class="timeline-chart"></div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 题材详情弹窗 -->
    <el-dialog v-model="detailVisible" :title="`${detailSector.sector_name || ''} - 详情`" width="700px">
      <el-descriptions :column="2" border v-if="detailSector.sector_name">
        <el-descriptions-item label="题材名称">{{ detailSector.sector_name }}</el-descriptions-item>
        <el-descriptions-item label="题材类型">
          <el-tag :type="themeType(detailSector.theme_type)">{{ detailSector.theme_type }}</el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="涨停家数">{{ detailSector.limit_up_count }}</el-descriptions-item>
        <el-descriptions-item label="最高连板">{{ detailSector.board_height }} 板</el-descriptions-item>
        <el-descriptions-item label="资金流入">{{ ((detailSector.capital_inflow || 0) / 10000).toFixed(1) }}亿</el-descriptions-item>
        <el-descriptions-item label="资金流出">{{ ((detailSector.capital_outflow || 0) / 10000).toFixed(1) }}亿</el-descriptions-item>
        <el-descriptions-item label="近3日涨停数">{{ (detailSector.recent_3d_counts || []).join(' → ') }}</el-descriptions-item>
        <el-descriptions-item label="趋势判断">{{ detailSector.trend }}</el-descriptions-item>
      </el-descriptions>

      <el-divider>龙头股列表</el-divider>
      <el-table :data="detailSector.leading_stocks || []" size="small">
        <el-table-column prop="code" label="代码" width="90" />
        <el-table-column prop="name" label="名称" width="100" />
        <el-table-column prop="board_height" label="连板" width="60" />
      </el-table>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, nextTick } from 'vue'
import { sectorAPI } from '../api'
import * as echarts from 'echarts'

const sectors = ref([])
const themeFilter = ref('all')
const detailVisible = ref(false)
const detailSector = ref({})
const timelineRef = ref(null)

const filteredSectors = computed(() => {
  if (themeFilter.value === 'all') return sectors.value
  return sectors.value.filter(s => s.theme_type === themeFilter.value)
})

const themeType = (t) => t === '主线' ? 'danger' : t === '支线' ? 'warning' : 'info'
const trendTag = (t) => t === '加强' ? 'success' : t === '分化' ? 'danger' : 'info'

function showDetail(row) {
  detailSector.value = row
  detailVisible.value = true
}

async function fetchData() {
  try {
    const [listRes, timelineRes] = await Promise.all([
      sectorAPI.getList(),
      sectorAPI.getTimeline(),
    ])
    sectors.value = listRes.data.data || []

    await nextTick()
    renderTimeline(timelineRes.data.data || [])
  } catch (e) {
    console.error('加载题材数据失败:', e)
  }
}

function renderTimeline(timeline) {
  if (!timelineRef.value || !timeline.length) return
  const chart = echarts.init(timelineRef.value)

  const sectors = [...new Set(timeline.map(t => t.sector_name))]
  const times = [...new Set(timeline.map(t => t.time))].sort()
  const seriesData = sectors.map(sector => {
    const sectorData = timeline.filter(t => t.sector_name === sector)
    return {
      name: sector,
      type: 'scatter',
      data: sectorData.map(t => [times.indexOf(t.time), sectors.indexOf(sector), t.board_height || 1]),
      symbolSize: d => (d[2] || 1) * 8,
    }
  })

  chart.setOption({
    tooltip: {
      formatter: (p) => {
        const t = timeline.find(item =>
          item.sector_name === sectors[p.data[1]] && item.time === times[p.data[0]]
        )
        return t ? `${t.stock_name}(${t.stock_code})<br/>${t.sector_name} ${t.board_height}板 ${t.time}` : ''
      }
    },
    xAxis: { type: 'category', data: times, name: '时间' },
    yAxis: { type: 'category', data: sectors, name: '题材' },
    series: seriesData,
    grid: { left: 80, right: 20, top: 20, bottom: 30 },
  })
}

onMounted(fetchData)
</script>

<style scoped>
.timeline-chart { height: 500px; }
</style>
