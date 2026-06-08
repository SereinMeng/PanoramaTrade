<template>
  <div class="custom-template">
    <el-row :gutter="16">
      <!-- 模板列表 -->
      <el-col :span="6">
        <el-card shadow="hover">
          <template #header>📁 我的模板</template>
          <el-menu v-if="templates.length > 0" :default-active="activeTemplate" @select="loadTemplate">
            <el-menu-item v-for="t in templates" :key="t.template_name" :index="t.template_name">
              {{ t.template_name }}
              <el-button size="small" type="danger" link @click.stop="deleteTemplate(t.template_name)">删除</el-button>
            </el-menu-item>
          </el-menu>
          <el-empty v-else description="暂无模板" :image-size="60" />
          <el-button type="primary" style="width: 100%; margin-top: 12px" @click="showSaveDialog">+ 保存当前配置</el-button>
        </el-card>
      </el-col>

      <!-- 筛选条件配置 -->
      <el-col :span="18">
        <el-card shadow="hover">
          <template #header>🔧 复盘筛选条件配置</template>

          <el-form :model="config" label-width="100px" size="small">
            <el-form-item label="连板高度">
              <el-checkbox-group v-model="config.filter_board_height">
                <el-checkbox label="首板" /><el-checkbox label="2板" />
                <el-checkbox label="3板" /><el-checkbox label="4板" />
                <el-checkbox label="5板+" />
              </el-checkbox-group>
            </el-form-item>

            <el-form-item label="板块类型">
              <el-checkbox-group v-model="config.filter_market_type">
                <el-checkbox label="主板" /><el-checkbox label="创业板" />
                <el-checkbox label="科创板" /><el-checkbox label="北交所" />
              </el-checkbox-group>
            </el-form-item>

            <el-form-item label="涨停类型">
              <el-checkbox-group v-model="config.filter_board_type">
                <el-checkbox label="一字板" /><el-checkbox label="T字板" />
                <el-checkbox label="换手板" /><el-checkbox label="反包板" />
              </el-checkbox-group>
            </el-form-item>

            <el-form-item label="封板时间">
              <el-checkbox-group v-model="config.filter_seal_time_range">
                <el-checkbox label="09:30-10:00" /><el-checkbox label="10:00-11:00" />
                <el-checkbox label="11:00-11:30" /><el-checkbox label="13:00-14:00" />
                <el-checkbox label="14:00-15:00" />
              </el-checkbox-group>
            </el-form-item>

            <el-form-item label="市值范围">
              <el-radio-group v-model="config.filter_market_cap_range">
                <el-radio label="">不限</el-radio>
                <el-radio label="<20亿">小于20亿</el-radio>
                <el-radio label="20亿-50亿">20-50亿</el-radio>
                <el-radio label="50亿-100亿">50-100亿</el-radio>
                <el-radio label="100亿-500亿">100-500亿</el-radio>
                <el-radio label=">500亿">大于500亿</el-radio>
              </el-radio-group>
            </el-form-item>

            <el-form-item label="排除ST">
              <el-switch v-model="config.exclude_st" />
            </el-form-item>

            <el-divider />

            <el-form-item label="显示模块">
              <el-checkbox-group v-model="config.enabled_modules">
                <el-checkbox label="market_mood">市场情绪</el-checkbox>
                <el-checkbox label="board_hierarchy">连板梯队</el-checkbox>
                <el-checkbox label="broken_board">炸板复盘</el-checkbox>
                <el-checkbox label="sector_rotation">题材轮动</el-checkbox>
                <el-checkbox label="dragon_tiger">龙虎榜</el-checkbox>
              </el-checkbox-group>
            </el-form-item>

            <el-form-item label="排序字段">
              <el-select v-model="config.sort_field" style="width:150px">
                <el-option label="连板高度" value="board_height" />
                <el-option label="封板时间" value="first_seal_time" />
              </el-select>
              <el-radio-group v-model="config.sort_order" style="margin-left: 12px">
                <el-radio value="desc">降序</el-radio>
                <el-radio value="asc">升序</el-radio>
              </el-radio-group>
            </el-form-item>
          </el-form>
        </el-card>
      </el-col>
    </el-row>

    <!-- 保存模板对话框 -->
    <el-dialog v-model="saveDialogVisible" title="保存自定义模板" width="400px">
      <el-form :model="saveForm">
        <el-form-item label="模板名称">
          <el-input v-model="saveForm.template_name" placeholder="请输入模板名称" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="saveDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="saveTemplate">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { templateAPI } from '../api'
import { ElMessage, ElMessageBox } from 'element-plus'

const templates = ref([])
const activeTemplate = ref('')
const saveDialogVisible = ref(false)
const saveForm = reactive({ template_name: '' })

const config = reactive({
  filter_board_height: [],
  filter_market_type: [],
  filter_board_type: [],
  filter_seal_time_range: [],
  filter_market_cap_range: '',
  exclude_st: true,
  enabled_modules: ['market_mood', 'board_hierarchy', 'broken_board', 'sector_rotation', 'dragon_tiger'],
  sort_field: 'board_height',
  sort_order: 'desc',
})

async function fetchTemplates() {
  try {
    const res = await templateAPI.getList()
    templates.value = res.data.data || []
  } catch (e) {
    console.error('加载模板失败:', e)
  }
}

async function loadTemplate(name) {
  try {
    const res = await templateAPI.apply(name)
    if (res.data.code === 0) {
      const t = res.data.data
      Object.assign(config, t.filters, t.sort || {}, { enabled_modules: t.enabled_modules || [] })
      activeTemplate.value = name
      ElMessage.success(`已加载模板: ${name}`)
    }
  } catch (e) {
    console.error('加载模板失败:', e)
  }
}

function showSaveDialog() {
  saveForm.template_name = activeTemplate.value || ''
  saveDialogVisible.value = true
}

async function saveTemplate() {
  if (!saveForm.template_name) {
    ElMessage.warning('请输入模板名称')
    return
  }
  try {
    const data = {
      template_name: saveForm.template_name,
      ...config,
    }
    await templateAPI.save(data)
    ElMessage.success('模板保存成功')
    saveDialogVisible.value = false
    activeTemplate.value = saveForm.template_name
    fetchTemplates()
  } catch (e) {
    ElMessage.error('保存失败')
  }
}

async function deleteTemplate(name) {
  try {
    await ElMessageBox.confirm(`确定删除模板 "${name}" ?`, '确认删除', { type: 'warning' })
    await templateAPI.delete(name)
    if (activeTemplate.value === name) {
      activeTemplate.value = ''
      const res = await templateAPI.getDefault()
      Object.assign(config, res.data.data.filters, res.data.data.sort, { enabled_modules: res.data.data.enabled_modules || [] })
    }
    ElMessage.success('删除成功')
    fetchTemplates()
  } catch (e) {
    // 取消
  }
}

onMounted(async () => {
  await fetchTemplates()
  if (templates.value.length === 0) {
    try {
      const res = await templateAPI.getDefault()
      Object.assign(config, res.data.data.filters, res.data.data.sort || {}, { enabled_modules: res.data.data.enabled_modules || [] })
    } catch (e) {}
  }
})
</script>
