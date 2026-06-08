<template>
  <div class="dragon-tiger">
    <el-row :gutter="16">
      <!-- 资金流向汇总 -->
      <el-col :span="24">
        <el-card shadow="hover" class="capital-summary">
          <template #header>💰 龙虎榜资金流向汇总</template>
          <el-row :gutter="16">
            <el-col :span="6" v-for="item in capitalItems" :key="item.label">
              <div class="capital-item">
                <div class="capital-label">{{ item.label }}</div>
                <div class="capital-value" :style="{ color: item.value > 0 ? '#f56c6c' : '#67c23a' }">
                  {{ (item.value / 10000).toFixed(2) }} 亿
                </div>
              </div>
            </el-col>
          </el-row>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="16" style="margin-top: 16px">
      <!-- 席位排名 -->
      <el-col :span="12">
        <el-card shadow="hover">
          <template #header>
            机构/游资 席位排名
            <el-select v-model="seatTypeFilter" size="small" style="width: 100px; margin-left: 12px" placeholder="全部">
              <el-option label="全部" value="" />
              <el-option label="机构" value="机构" />
              <el-option label="游资" value="游资" />
              <el-option label="量化" value="量化" />
            </el-select>
          </template>
          <el-table :data="filteredSeats" stripe size="small" max-height="400">
            <el-table-column type="index" label="排名" width="60" />
            <el-table-column label="席位名称" width="160">
              <template #default="{ row }">{{ row._id?.seat_name || '-' }}</template>
            </el-table-column>
            <el-table-column label="类型" width="70">
              <template #default="{ row }">
                <el-tag size="small">{{ row._id?.seat_type || '-' }}</el-tag>
              </template>
            </el-table-column>
            <el-table-column label="净买入" width="110" sortable>
              <template #default="{ row }">
                <span :style="{ color: row.net_amount > 0 ? '#f56c6c' : '#67c23a' }">
                  {{ (row.net_amount / 10000).toFixed(2) }}亿
                </span>
              </template>
            </el-table-column>
            <el-table-column label="操作股票" min-width="180">
              <template #default="{ row }">
                <el-tag v-for="s in (row.stocks || []).slice(0, 5)" :key="s"
                        size="small" style="margin: 1px">{{ s }}</el-tag>
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-col>

      <!-- 题材统计 + 联动买入 -->
      <el-col :span="12">
        <el-card shadow="hover" style="margin-bottom: 16px">
          <template #header>🔥 龙虎榜热门题材</template>
          <el-table :data="themeStats" stripe size="small" max-height="200">
            <el-table-column label="题材" width="120">
              <template #default="{ row }">{{ row._id || '-' }}</template>
            </el-table-column>
            <el-table-column label="净买入" width="120" sortable>
              <template #default="{ row }">{{ (row.net_amount / 10000).toFixed(2) }}亿</template>
            </el-table-column>
            <el-table-column label="涉及股票" min-width="150">
              <template #default="{ row }">{{ (row.stock_count || 0) }}只</template>
            </el-table-column>
          </el-table>
        </el-card>

        <el-card shadow="hover">
          <template #header>🤝 席位联动买入 (多席位同时净买入)</template>
          <el-table :data="jointBuys" stripe size="small" max-height="200">
            <el-table-column label="股票" width="140">
              <template #default="{ row }">{{ row.stock_name || row._id }}</template>
            </el-table-column>
            <el-table-column label="席位数量" width="80">{{ row.seat_count || 0 }}</el-table-column>
            <el-table-column label="净买入合计" width="120">
              <template #default="{ row }">{{ (row.total_net_buy / 10000).toFixed(2) }}亿</template>
            </el-table-column>
            <el-table-column label="参与席位" min-width="200">
              <template #default="{ row }">
                <el-tag v-for="s in (row.seats || []).slice(0, 3)" :key="s.name"
                        size="small" style="margin: 1px">{{ s.name }}</el-tag>
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { dragonTigerAPI } from '../api'

const capitalFlow = ref({})
const seatRanking = ref([])
const themeStats = ref([])
const jointBuys = ref([])
const seatTypeFilter = ref('')

const capitalItems = computed(() => [
  { label: '总买入额', value: capitalFlow.value.total_buy || 0 },
  { label: '总卖出额', value: capitalFlow.value.total_sell || 0 },
  { label: '净流入', value: capitalFlow.value.net_flow || 0 },
  { label: '机构净流入', value: capitalFlow.value.institutional_net || 0 },
  { label: '游资净流入', value: capitalFlow.value.retail_net || 0 },
  { label: '量化净流入', value: capitalFlow.value.quantitative_net || 0 },
])

const filteredSeats = computed(() => {
  if (!seatTypeFilter.value) return seatRanking.value
  return seatRanking.value.filter(s => s._id?.seat_type === seatTypeFilter.value)
})

onMounted(async () => {
  try {
    const [flowRes, seatRes, themeRes, jointRes] = await Promise.all([
      dragonTigerAPI.getCapitalFlow(),
      dragonTigerAPI.getSeatRanking(),
      dragonTigerAPI.getThemeStatistics(),
      dragonTigerAPI.getJointBuy(),
    ])
    capitalFlow.value = flowRes.data.data || {}
    seatRanking.value = seatRes.data.data || []
    themeStats.value = themeRes.data.data || []
    jointBuys.value = jointRes.data.data || []
  } catch (e) {
    console.error('加载龙虎榜数据失败:', e)
  }
})
</script>

<style scoped>
.capital-item { text-align: center; padding: 12px; }
.capital-label { font-size: 13px; color: #909399; }
.capital-value { font-size: 22px; font-weight: bold; margin-top: 4px; }
</style>
