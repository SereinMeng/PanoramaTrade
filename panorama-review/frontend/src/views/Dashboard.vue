<template>
  <div class="dashboard">
    <!-- 市场情绪卡片 - 8大指标 -->
    <el-row :gutter="12">
      <el-col :span="3" v-for="card in cards" :key="card.key || card.title">
        <el-card shadow="hover" class="metric-card">
          <div class="card-title">{{ card.title }}</div>
          <div class="card-value" :style="{ color: card.color }">{{ card.value }}</div>
          <div class="card-unit">{{ card.unit }}</div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 赚钱效应评分 -->
    <el-row :gutter="16" style="margin-top: 16px">
      <el-col :span="8">
        <el-card shadow="hover">
          <template #header>💰 赚钱效应评分</template>
          <div class="score-display">
            <el-progress
              type="dashboard"
              :percentage="Math.abs(scoreData.score || 0)"
              :status="scoreData.score > 0 ? 'success' : 'exception'"
              :color="scoreData.score > 0 ? '#67c23a' : '#f56c6c'"
            />
            <p class="score-label">{{ scoreData.level }}</p>
            <p class="score-desc">{{ scoreData.description }}</p>
          </div>
        </el-card>
      </el-col>

      <el-col :span="8">
        <el-card shadow="hover">
          <template #header>📈 连板统计</template>
          <el-descriptions :column="1" border>
            <el-descriptions-item label="涨停总数">{{ boardStats.total_count || 0 }}</el-descriptions-item>
            <el-descriptions-item label="最高连板">{{ boardStats.max_height || 0 }} 板</el-descriptions-item>
            <el-descriptions-item label="首板数量">{{ boardStats.first_board_count || 0 }}</el-descriptions-item>
            <el-descriptions-item label="平均连板">{{ (boardStats.avg_height || 0).toFixed(1) }} 板</el-descriptions-item>
          </el-descriptions>
        </el-card>
      </el-col>

      <el-col :span="8">
        <el-card shadow="hover">
          <template #header>💥 炸板概况</template>
          <el-descriptions :column="1" border>
            <el-descriptions-item label="炸板总数">{{ brokenSummary.total_broken || 0 }}</el-descriptions-item>
            <el-descriptions-item label="平均跌幅">{{ (brokenSummary.avg_drop_pct || 0).toFixed(1) }}%</el-descriptions-item>
            <el-descriptions-item label="平均换手">{{ (brokenSummary.avg_turnover || 0).toFixed(1) }}%</el-descriptions-item>
            <el-descriptions-item label="共性结论">{{ brokenSummary.common_conclusion || '-' }}</el-descriptions-item>
          </el-descriptions>
        </el-card>
      </el-col>
    </el-row>

    <!-- 题材强度排名 -->
    <el-row :gutter="16" style="margin-top: 16px">
      <el-col :span="24">
        <el-card shadow="hover">
          <template #header>🏆 题材强度 TOP10</template>
          <el-table :data="sectorRanking" stripe style="width: 100%" size="small">
            <el-table-column type="index" label="排名" width="60" />
            <el-table-column prop="sector_name" label="题材名称" width="150" />
            <el-table-column prop="theme_type" label="类型" width="80">
              <template #default="{ row }">
                <el-tag :type="themeTypeColor(row.theme_type)" size="small">{{ row.theme_type }}</el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="limit_up_count" label="涨停家数" width="100" sortable />
            <el-table-column prop="board_height" label="最高连板" width="100" />
            <el-table-column prop="trend" label="趋势" width="80">
              <template #default="{ row }">
                <el-tag :type="trendColor(row.trend)" size="small">{{ row.trend }}</el-tag>
              </template>
            </el-table-column>
            <el-table-column label="龙头股" min-width="200">
              <template #default="{ row }">
                <el-tag
                  v-for="stock in (row.leading_stocks || []).slice(0, 3)"
                  :key="stock.code || stock.stock_code"
                  size="small"
                  style="margin-right: 4px"
                >
                  {{ stock.name || stock.stock_name }}
                </el-tag>
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { marketAPI, boardAPI, brokenAPI, sectorAPI } from '../api'

const cards = ref([])
const scoreData = ref({})
const boardStats = ref({})
const brokenSummary = ref({})
const sectorRanking = ref([])

const themeTypeColor = (type) => {
  return type === '主线' ? 'danger' : type === '支线' ? 'warning' : 'info'
}
const trendColor = (trend) => {
  return trend === '加强' ? 'success' : trend === '分化' ? 'danger' : 'info'
}

onMounted(async () => {
  try {
    const [cardsRes, scoreRes, boardRes, brokenRes, sectorRes] = await Promise.all([
      marketAPI.getSummaryCards(),
      marketAPI.getProfitLossScore(),
      boardAPI.getStatistics(),
      brokenAPI.getCommonFeatures(),
      sectorAPI.getRanking(),
    ])
    cards.value = cardsRes.data.data || []
    scoreData.value = scoreRes.data.data || {}
    boardStats.value = boardRes.data.data || {}
    brokenSummary.value = brokenRes.data.data || {}
    sectorRanking.value = sectorRes.data.data || []
  } catch (e) {
    console.error('加载首页数据失败:', e)
  }
})
</script>

<style scoped>
.metric-card { 
  text-align: center; 
  min-height: 110px;
  padding: 12px 8px;
}
.card-title { 
  font-size: 12px; 
  color: #909399; 
  margin-bottom: 6px; 
  white-space: normal;
  line-height: 1.4;
  height: 34px;
  display: flex;
  align-items: center;
  justify-content: center;
}
.card-value { 
  font-size: 22px; 
  font-weight: bold; 
  line-height: 1.2;
}
.card-unit { 
  font-size: 11px; 
  color: #c0c4cc; 
  margin-top: 4px;
}

.score-display { text-align: center; }
.score-label { font-size: 18px; font-weight: bold; margin-top: 8px; }
.score-desc { font-size: 13px; color: #909399; margin-top: 4px; }
</style>
