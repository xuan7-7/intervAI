<script setup>
import { ref, watch } from 'vue'
import { useRoute } from 'vue-router'

const route = useRoute()
const activeMenu = ref('/')

watch(() => route.path, (path) => {
  activeMenu.value = path
}, { immediate: true })
</script>

<template>
  <div id="app-layout">
    <!-- 顶部导航栏 -->
    <el-menu
      :default-active="activeMenu"
      mode="horizontal"
      :ellipsis="false"
      class="nav-bar"
    >
      <!-- 左侧 Logo -->
      <el-menu-item class="logo-item" disabled>
        <span class="logo-text">IntervAI</span>
      </el-menu-item>

      <!-- 中间菜单 -->
      <div class="menu-center">
        <el-menu-item index="/">
          <router-link to="/">首页</router-link>
        </el-menu-item>
        <el-menu-item index="/questions">
          <router-link to="/questions">面试题库</router-link>
        </el-menu-item>
        <el-menu-item index="/mock-interview">
          <router-link to="/mock-interview">模拟面试</router-link>
        </el-menu-item>
        <el-menu-item index="/reports">
          <router-link to="/reports">报告中心</router-link>
        </el-menu-item>
      </div>

      <!-- 右侧入口 -->
      <el-menu-item index="/help" class="help-item">
        <router-link to="/help">帮助与反馈</router-link>
      </el-menu-item>
    </el-menu>

    <!-- 页面内容 -->
    <main class="main-content">
      <router-view />
    </main>
  </div>
</template>

<style>
/* 全局重置 */
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

body {
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
  color: #333;
  background: #f5f5f5;
}

a {
  text-decoration: none;
  color: inherit;
}

#app-layout {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
}

/* 导航栏 */
.nav-bar {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  z-index: 1000;
  display: flex;
  align-items: center;
  padding: 0 24px;
  height: 60px;
  border-bottom: 1px solid #e8e8e8;
}

.logo-item,
.logo-item.is-disabled {
  font-size: 20px;
  font-weight: 700;
  letter-spacing: 1px;
  color: #222 !important;
  cursor: default !important;
  opacity: 1 !important;
}

.menu-center {
  display: flex;
  flex: 1;
  justify-content: center;
}

.help-item {
  margin-left: auto;
}

/* 内容区域 */
.main-content {
  margin-top: 60px;
  flex: 1;
  padding: 32px;
  max-width: 1200px;
  width: 100%;
  margin-left: auto;
  margin-right: auto;
}
</style>
