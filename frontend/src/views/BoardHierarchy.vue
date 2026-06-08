<template>
  <div class="board-hierarchy">
    <!-- 顶部筛选栏 -->
    <el-card shadow="hover" class="filter-bar">
      <el-form :inline="true" :model="filters" size="small">
        <el-form-item label="连板高度">
          <el-select v-model="filters.board_height" placeholder="全部" clearable style="width:100px">
            <el-option label="首板" :value="1" />
            <el-option label="2板" :value="2" />
            <el-option label="3板" :value="3" />
            <el-option label="4板" :value="4" />
            <el-option label="5板+" :value="5" />
          </el-select>
        </el-form-item>
        <el-form-item label="板块类型">
          <el-select v-model="filters.market_type" placeholder="全部" clearable style="width:130px">
            <el-option label="主板" value="主板" />
            <el-option label="创业板(20%)" value="创业板" />
            <el-option label="科创板(688)" value="科创板" />
            <el-option label="北交所(30)" value="北交所" />
          </el-select>
        </el-form-item>
        <el-form-item label="涨停类型">
          <el-select v-model="filters.board_type" placeholder="全部" clearable style="width:110px">
            <el-option label="一字板" value="一字板" />
            <el-option label="T字板" value="T字板" />
            <el-option label="换手板" value="换手板" />
            <el-option label="反包板" value="反包板" />
          </el-select>
        </el-form-item>
        <el-form-item label="排序">
          <el-select v-model="filters.sort_field" style="width:120px">
            <el-option label="连板数" value="board_height" />
            <el-option label="封板时间" value="first_seal_time" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-checkbox v-model="filters.exclude_st">排除ST</el-checkbox>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="fetchBoard">查询</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- 连板梯队分层展示 -->
    <div v-for="(stocks, height) in hierarchy" :key="height" style="margin-top: 16px">
      <el-card shadow="hover">
        <template #header>
          <div class="height-header">
            <el-tag :type="heightTagType(height)" size="large">
              {{ height }}板 ({{ stocks.length }}只)
            </el-tag>
            <el-button size="small" type="text" @click="toggleCollapse(height)">
              {{ collapsed[height] ? '展开' : '折叠' }}
            </el-button>
          </div>
        </template>

        <el-collapse-transition>
          <div v-show="!collapsed[height]">
            <el-table :data="stocks" stripe size="small" @row-click="showDetail">
              <el-table-column prop="stock_code" label="代码" width="90" />
              <el-table-column prop="stock_name" label="名称" width="100" />
              <el-table-column prop="board_type" label="类型" width="80">
                <template #default="{ row }">
                  <el-tag size="small" :type="boardTypeColor(row.board_type)">{{ row.board_type }}</el-tag>
                </template>
              </el-table-column>
              <el-table-column prop="sector_name" label="题材" width="120" />
              <el-table-column prop="first_seal_time" label="首封时间" width="100" sortable />
              <el-table-column prop="seal_amount" label="封单(万)" width="100" sortable />
              <el-table-column prop="seal_ratio" label="封单强度" width="90">
                <template #default="{ row }">{{ (row.seal_ratio || 0).toFixed(1) }}%</template>
              </el-table-column>
              <el-table-column prop="open_count" label="开板" width="60" />
              <el-table-column prop="change_pct" label="涨幅" width="80">
                <template #default="{ row }">
                  <span :style="{ color: row.change_pct > 0 ? '#f56c6c' : '#67c23a' }">
                    {{ (row.change_pct || 0).toFixed(1) }}%
                  </span>
                </template>
              </el-table-column>
              <el-table-column prop="market_cap" label="流通市值(亿)" width="110" />
              <el-table-column prop="market_type" label="板块" width="80" />
            </el-table>
          </div>
        </el-collapse-transition>
      </el-card>
    </div>

    <!-- 个股详情弹窗 -->
    <el-dialog v-model="detailVisible" :title="`${detailStock.stock_name || ''} - 打板详情`" width="600px">
      <el-descriptions :column="2" border v-if="detailStock.stock_code">
        <el-descriptions-item label="股票代码">{{ detailStock.stock_code }}</el-descriptions-item>
        <el-descriptions-item label="股票名称">{{ detailStock.stock_name }}</el-descriptions-item>
        <el-descriptions-item label="连板高度">{{ detailStock.board_height }} 板</el-descriptions-item>
        <el-descriptions-item label="涨停类型">{{ detailStock.board_type }}</el-descriptions-item>
        <el-descriptions-item label="所属题材">{{ detailStock.sector_name || '-' }}</el-descriptions-item>
        <el-descriptions-item label="板块类型">{{ detailStock.market_type }}</el-descriptions-item>
        <el-descriptions-item label="首次封板">{{ detailStock.first_seal_time || '-' }}</el-descriptions-item>
        <el-descriptions-item label="最后封板">{{ detailStock.last_seal_time || '-' }}</el-descriptions-item>
        <el-descriptions-item label="封单金额">{{ (detailStock.seal_amount || 0).toFixed(0) }} 万</el-descriptions-item>
        <el-descriptions-item label="封单强度">{{ (detailStock.seal_ratio || 0).toFixed(1) }}%</el-descriptions-item>
        <el-descriptions-item label="开板次数">{{ detailStock.open_count || 0 }} 次</el-descriptions-item>
        <el-descriptions-item label="涨幅">{{ (detailStock.change_pct || 0).toFixed(1) }}%</el-descriptions-item>
        <el-descriptions-item label="流通市值">{{ (detailStock.market_cap || 0).toFixed(1) }} 亿</el-descriptions-item>
        <el-descriptions-item label="是否为ST">{{ detailStock.is_st ? '是' : '否' }}</el-descriptions-item>
      </el-descriptions>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { boardAPI } from '../api'

const hierarchy = ref({})
const collapsed = ref({})
const filters = reactive({
  board_height: null, market_type: null, board_type: null,
  sort_field: 'board_height', sort_order: 'desc', exclude_st: true,
})
const detailVisible = ref(false)
const detailStock = ref({})

const heightTagType = (h) => {
  if (h >= 5) return 'danger'
  if (h >= 3) return 'warning'
  return 'info'
}

const boardTypeColor = (t) => {
  return t === '一字板' ? 'danger' : t === 'T字板' ? 'warning' : 'info'
}

function toggleCollapse(height) {
  collapsed.value[height] = !collapsed.value[height]
}

function showDetail(row) {
  detailStock.value = row
  detailVisible.value = true
}

async function fetchBoard() {
  try {
    const res = await boardAPI.filter(filters)
    const data = res.data.data || []
    // 按连板高度分组
    const grouped = {}
    data.forEach(item => {
      const h = item.board_height || 1
      if (!grouped[h]) grouped[h] = []
      grouped[h].push(item)
    })
    hierarchy.value = grouped
  } catch (e) {
    console.error('加载连板数据失败:', e)
  }
}

onMounted(fetchBoard)
</script>

<style scoped>
.filter-bar { margin-bottom: 0; }
.height-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
}
</style>
