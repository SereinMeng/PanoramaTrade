<template>
  <div class="broken-board">
    <!-- 筛选栏 -->
    <el-card shadow="hover" class="filter-bar">
      <el-form :inline="true" :model="filters" size="small">
        <el-form-item label="题材">
          <el-input v-model="filters.sector" placeholder="输入题材名称" clearable style="width:130px" />
        </el-form-item>
        <el-form-item label="连板高度">
          <el-select v-model="filters.board_height" placeholder="全部" clearable style="width:100px">
            <el-option label="首板" :value="1" /><el-option label="2板" :value="2" />
            <el-option label="3板" :value="3" /><el-option label="4板+" :value="4" />
          </el-select>
        </el-form-item>
        <el-form-item label="回封状态">
          <el-select v-model="filters.re_seal_status" placeholder="全部" clearable style="width:130px">
            <el-option label="已回封" value="已回封" />
            <el-option label="部分回封" value="部分回封" />
            <el-option label="未回封" value="未回封" />
            <el-option label="多次开板未回封" value="多次开板未回封" />
          </el-select>
        </el-form-item>
        <el-form-item label="最低开板次数">
          <el-input-number v-model="filters.open_count_min" :min="0" :max="20" style="width:100px" />
        </el-form-item>
        <el-form-item label="最低换手率(%)">
          <el-input-number v-model="filters.turnover_min" :min="0" :max="100" style="width:100px" />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="fetchData">查询</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <el-row :gutter="16" style="margin-top: 16px">
      <!-- 炸板列表 -->
      <el-col :span="16">
        <el-card shadow="hover">
          <template #header>💥 炸板股列表 ({{ brokenList.length }}只)</template>
          <el-table :data="brokenList" stripe size="small" max-height="500">
            <el-table-column prop="stock_code" label="代码" width="90" />
            <el-table-column prop="stock_name" label="名称" width="100" />
            <el-table-column prop="sector_name" label="题材" width="120" />
            <el-table-column prop="board_height" label="高度" width="60">
              <template #default="{ row }">{{ row.board_height }}板</template>
            </el-table-column>
            <el-table-column prop="open_count" label="开板次数" width="80" sortable />
            <el-table-column prop="first_break_time" label="首炸时间" width="100" sortable />
            <el-table-column prop="daily_drop_pct" label="日内跌幅" width="90" sortable>
              <template #default="{ row }">
                <el-tag type="danger">{{ (row.daily_drop_pct || 0).toFixed(1) }}%</el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="re_seal_status" label="回封情况" width="130">
              <template #default="{ row }">
                <el-tag size="small" :type="reSealColor(row.re_seal_status)">{{ row.re_seal_status }}</el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="turnover_rate" label="换手率" width="80">
              <template #default="{ row }">{{ (row.turnover_rate || 0).toFixed(1) }}%</template>
            </el-table-column>
            <el-table-column prop="market_cap" label="市值(亿)" width="90" />
            <el-table-column prop="is_leader" label="龙头" width="60">
              <template #default="{ row }">
                <el-tag v-if="row.is_leader" type="danger" size="small">龙头</el-tag>
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-col>

      <!-- 炸板分析面板 -->
      <el-col :span="8">
        <el-card shadow="hover" style="margin-bottom: 16px">
          <template #header>📊 板块炸板分布</template>
          <div ref="sectorPieRef" style="height: 260px"></div>
        </el-card>

        <el-card shadow="hover">
          <template #header>🔍 共性特征分析</template>
          <el-descriptions :column="1" border size="small">
            <el-descriptions-item label="炸板总数">{{ features.total_broken || 0 }}</el-descriptions-item>
            <el-descriptions-item label="平均跌幅">{{ (features.avg_drop_pct || 0).toFixed(1) }}%</el-descriptions-item>
            <el-descriptions-item label="平均换手">{{ (features.avg_turnover || 0).toFixed(1) }}%</el-descriptions-item>
            <el-descriptions-item label="平均开板">{{ (features.avg_open_count || 0).toFixed(1) }}次</el-descriptions-item>
            <el-descriptions-item label="核心结论">
              <span style="color: #e6a23c; font-weight: bold">{{ features.common_conclusion || '-' }}</span>
            </el-descriptions-item>
          </el-descriptions>

          <el-divider />

          <div v-if="features.time_distribution">
            <p style="font-weight: bold; margin-bottom: 8px">⏰ 炸板时间分布</p>
            <div v-for="(count, slot) in features.time_distribution" :key="slot" style="margin-bottom: 4px">
              <span style="font-size: 12px">{{ slot }}</span>
              <el-progress :percentage="count / features.total_broken * 100" :stroke-width="8" :show-text="false" />
              <span style="font-size: 12px">{{ count }}只</span>
            </div>
          </div>

          <el-divider />

          <div v-if="features.type_distribution">
            <p style="font-weight: bold; margin-bottom: 8px">📋 涨停类型分布</p>
            <el-tag v-for="(count, type) in features.type_distribution" :key="type"
                    style="margin: 2px" size="small">{{ type }}: {{ count }}</el-tag>
          </div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, nextTick } from 'vue'
import { brokenAPI } from '../api'
import * as echarts from 'echarts'

const brokenList = ref([])
const features = ref({})
const filters = reactive({
  sector: null, board_height: null, re_seal_status: null,
  open_count_min: null, turnover_min: null,
  sort_field: 'daily_drop_pct', sort_order: 'desc', limit: 200,
})
const sectorPieRef = ref(null)

function reSealColor(status) {
  return status === '已回封' ? 'success' : status === '部分回封' ? 'warning' : 'danger'
}

async function fetchData() {
  try {
    const params = {}
    Object.keys(filters).forEach(k => { if (filters[k] !== null && filters[k] !== '') params[k] = filters[k] })
    const [listRes, featRes, sectorRes] = await Promise.all([
      brokenAPI.getList(params),
      brokenAPI.getCommonFeatures(),
      brokenAPI.getSectorBreakdown(),
    ])
    brokenList.value = listRes.data.data || []
    features.value = featRes.data.data || {}

    await nextTick()
    renderSectorPie(sectorRes.data.data || [])
  } catch (e) {
    console.error('加载炸板数据失败:', e)
  }
}

function renderSectorPie(data) {
  if (!sectorPieRef.value) return
  const chart = echarts.init(sectorPieRef.value)
  chart.setOption({
    tooltip: { trigger: 'item', formatter: '{b}: {c}只 ({d}%)' },
    series: [{
      type: 'pie', radius: ['40%', '70%'],
      data: data.slice(0, 10).map(d => ({ name: d._id || d.sector_name || '未知', value: d.broken_count || 0 })),
      label: { formatter: '{b}\n{d}%' },
    }]
  })
}

onMounted(fetchData)
</script>
