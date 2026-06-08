<template>
  <div class="trading-review">
    <el-row :gutter="16">
      <el-col :span="24">
        <el-card shadow="hover" style="margin-bottom: 16px">
          <el-button type="primary" @click="showImport = true">
            <el-icon><Upload /></el-icon> 交割单一键导入
          </el-button>
          <el-button @click="fetchRecords">刷新列表</el-button>
        </el-card>
      </el-col>
    </el-row>

    <!-- 打板交易核心指标 -->
    <el-row :gutter="16" v-if="boardStats.total_trades">
      <el-col :span="6" v-for="stat in statCards" :key="stat.label">
        <el-card shadow="hover" class="stat-card">
          <div class="stat-label">{{ stat.label }}</div>
          <div class="stat-value" :style="{ color: stat.color }">{{ stat.value }}</div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 交易记录列表 -->
    <el-card shadow="hover" style="margin-top: 16px">
      <template #header>📋 交易记录</template>
      <el-tabs v-model="activeTab">
        <el-tab-pane label="全部交易" name="all" />
        <el-tab-pane label="打板交易" name="board" />
      </el-tabs>
      <el-table :data="filteredRecords" stripe size="small" max-height="400">
        <el-table-column prop="trade_date" label="日期" width="110" />
        <el-table-column prop="stock_code" label="代码" width="90" />
        <el-table-column prop="stock_name" label="名称" width="100" />
        <el-table-column prop="trade_type" label="方向" width="60">
          <template #default="{ row }">
            <el-tag :type="row.trade_type === '买入' ? 'danger' : 'success'" size="small">{{ row.trade_type }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="price" label="价格" width="80" />
        <el-table-column prop="quantity" label="数量" width="80" />
        <el-table-column prop="amount" label="金额" width="100" />
        <el-table-column prop="profit_loss" label="盈亏" width="100" sortable>
          <template #default="{ row }">
            <span :style="{ color: row.profit_loss > 0 ? '#f56c6c' : '#67c23a', fontWeight: 'bold' }">
              {{ (row.profit_loss || 0).toFixed(0) }}
            </span>
          </template>
        </el-table-column>
        <el-table-column prop="is_board_trade" label="打板" width="60">
          <template #default="{ row }">
            <el-tag v-if="row.is_board_trade" type="warning" size="small">是</el-tag>
            <span v-else>-</span>
          </template>
        </el-table-column>
        <el-table-column label="复盘" width="80">
          <template #default="{ row }">
            <el-button size="small" link @click="openReview(row)">复盘</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <!-- 导入对话框 -->
    <el-dialog v-model="showImport" title="交割单一键导入" width="500px">
      <el-upload
        drag
        :auto-upload="false"
        :on-change="handleFileChange"
        accept=".csv,.xlsx,.xls"
      >
        <el-icon class="el-icon--upload"><UploadFilled /></el-icon>
        <div>将 Excel/CSV 文件拖到此处，或点击上传</div>
        <template #tip>
          <div style="margin-top: 8px; color: #909399; font-size: 12px">
            支持同花顺/东方财富/通达信等主流券商交割单格式
          </div>
        </template>
      </el-upload>
      <template #footer>
        <el-button @click="showImport = false">取消</el-button>
        <el-button type="primary" @click="importFile" :loading="importing">开始导入</el-button>
      </template>
    </el-dialog>

    <!-- 复盘笔记对话框 -->
    <el-dialog v-model="reviewVisible" title="交易复盘" width="500px">
      <el-form :model="reviewForm" label-width="80px">
        <el-form-item label="买入逻辑">
          <el-input v-model="reviewForm.buy_reason" type="textarea" :rows="2" placeholder="为何买入？" />
        </el-form-item>
        <el-form-item label="卖出逻辑">
          <el-input v-model="reviewForm.sell_reason" type="textarea" :rows="2" placeholder="为何卖出？" />
        </el-form-item>
        <el-form-item label="操作判断">
          <el-radio-group v-model="reviewForm.is_correct">
            <el-radio :value="true">正确</el-radio>
            <el-radio :value="false">错误</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="复盘笔记">
          <el-input v-model="reviewForm.review_notes" type="textarea" :rows="3" placeholder="总结经验和教训" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="reviewVisible = false">取消</el-button>
        <el-button type="primary" @click="saveReview">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { tradingAPI } from '../api'
import axios from 'axios'
import { ElMessage } from 'element-plus'

const records = ref([])
const boardStats = ref({})
const activeTab = ref('all')
const showImport = ref(false)
const importing = ref(false)
const uploadFile = ref(null)
const reviewVisible = ref(false)
const reviewStock = ref({})
const reviewForm = ref({ buy_reason: '', sell_reason: '', is_correct: null, review_notes: '' })

const filteredRecords = computed(() => {
  if (activeTab.value === 'board') return records.value.filter(r => r.is_board_trade)
  return records.value
})

const statCards = computed(() => {
  const s = boardStats.value
  return [
    { label: '总交易数', value: s.total_trades || 0, color: '#303133' },
    { label: '胜率', value: (s.win_rate || 0) + '%', color: s.win_rate > 50 ? '#f56c6c' : '#67c23a' },
    { label: '炸板率', value: (s.broken_rate || 0) + '%', color: s.broken_rate > 30 ? '#e6a23c' : '#67c23a' },
    { label: '平均盈亏比', value: (s.avg_profit_loss_ratio || 0).toFixed(2), color: s.avg_profit_loss_ratio > 0 ? '#f56c6c' : '#67c23a' },
    { label: '最大盈利', value: (s.max_profit || 0).toFixed(0), color: '#f56c6c' },
    { label: '最大亏损', value: (s.max_loss || 0).toFixed(0), color: '#67c23a' },
  ]
})

function handleFileChange(file) {
  uploadFile.value = file.raw
}

async function importFile() {
  if (!uploadFile.value) { ElMessage.warning('请选择文件'); return }
  importing.value = true
  try {
    const formData = new FormData()
    formData.append('file', uploadFile.value)
    const res = await axios.post('/api/trading/import', formData)
    ElMessage.success(`导入成功: ${res.data.data.count} 条记录`)
    showImport.value = false
    fetchRecords()
    fetchBoardStats()
  } catch (e) {
    ElMessage.error('导入失败: ' + (e.response?.data?.detail || e.message))
  }
  importing.value = false
}

function openReview(row) {
  reviewStock.value = row
  reviewForm.value = {
    buy_reason: row.buy_reason || '',
    sell_reason: row.sell_reason || '',
    is_correct: row.is_correct,
    review_notes: row.review_notes || '',
  }
  reviewVisible.value = true
}

async function saveReview() {
  try {
    await axios.post(`/api/trading/review/${reviewStock.value._id || reviewStock.value.created_at}`, reviewForm.value)
    ElMessage.success('复盘记录已保存')
    reviewVisible.value = false
    fetchRecords()
  } catch (e) {
    ElMessage.error('保存失败')
  }
}

async function fetchRecords() {
  try {
    const res = await tradingAPI.getRecords({ limit: 200 })
    records.value = res.data.data || []
  } catch (e) {}
}

async function fetchBoardStats() {
  try {
    const res = await tradingAPI.getBoardStats()
    boardStats.value = res.data.data || {}
  } catch (e) {}
}

onMounted(() => { fetchRecords(); fetchBoardStats() })
</script>

<style scoped>
.stat-card { text-align: center; }
.stat-label { font-size: 13px; color: #909399; }
.stat-value { font-size: 24px; font-weight: bold; margin-top: 4px; }
</style>
