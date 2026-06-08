<template>
  <el-container class="app-container">
    <!-- 侧边导航 -->
    <el-aside width="220px" class="app-aside">
      <div class="logo">
        <h2>📊 全景复盘</h2>
        <p>V1.0 P0 核心功能</p>
      </div>
      <el-menu
        :default-active="activeMenu"
        router
        background-color="#1f2d3d"
        text-color="#bfcbd9"
        active-text-color="#409eff"
      >
        <el-menu-item index="/dashboard">
          <el-icon><HomeFilled /></el-icon>
          <span>全景复盘首页</span>
        </el-menu-item>

        <el-menu-item-group title="P0 一键打板全景复盘">
          <el-menu-item index="/market">
            <el-icon><TrendCharts /></el-icon>
            <span>市场情绪</span>
          </el-menu-item>
          <el-menu-item index="/board">
            <el-icon><List /></el-icon>
            <span>连板梯队</span>
          </el-menu-item>
          <el-menu-item index="/broken">
            <el-icon><WarningFilled /></el-icon>
            <span>炸板复盘</span>
          </el-menu-item>
          <el-menu-item index="/sector">
            <el-icon><Connection /></el-icon>
            <span>题材轮动</span>
          </el-menu-item>
          <el-menu-item index="/dragon-tiger">
            <el-icon><Money /></el-icon>
            <span>龙虎榜</span>
          </el-menu-item>
          <el-menu-item index="/template">
            <el-icon><SetUp /></el-icon>
            <span>自定义模板</span>
          </el-menu-item>
        </el-menu-item-group>

        <el-menu-item-group title="P0 个人交易复盘">
          <el-menu-item index="/trading">
            <el-icon><Document /></el-icon>
            <span>交易复盘</span>
          </el-menu-item>
        </el-menu-item-group>
      </el-menu>
    </el-aside>

    <!-- 主内容区 -->
    <el-container>
      <el-header class="app-header">
        <span class="page-title">{{ $route.meta.title || '全景复盘' }}</span>
        <div class="header-right">
          <el-tag type="info">数据采集状态</el-tag>
        </div>
      </el-header>
      <el-main class="app-main">
        <router-view />
      </el-main>
    </el-container>
  </el-container>
</template>

<script setup>
import { computed } from 'vue'
import { useRoute } from 'vue-router'

const route = useRoute()
const activeMenu = computed(() => route.path)
</script>

<style>
* { margin: 0; padding: 0; box-sizing: border-box; }

.app-container {
  height: 100vh;
}

.app-aside {
  background-color: #1f2d3d;
  overflow-y: auto;
}

.logo {
  padding: 16px;
  text-align: center;
  color: #fff;
}

.logo h2 {
  font-size: 18px;
  margin-bottom: 4px;
}

.logo p {
  font-size: 12px;
  color: #8c939d;
}

.app-header {
  background: #fff;
  border-bottom: 1px solid #e4e7ed;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 20px;
}

.page-title {
  font-size: 20px;
  font-weight: 600;
  color: #303133;
}

.app-main {
  background: #f5f7fa;
  padding: 20px;
  overflow-y: auto;
}

/* Element Plus 菜单样式覆盖 */
.el-menu-item-group__title {
  padding-left: 16px !important;
  font-size: 12px;
  color: #6b7b8d !important;
}
</style>
