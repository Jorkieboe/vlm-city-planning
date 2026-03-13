<template>
  <div class="app-container">
    <header>
      <h1>VLM City Planning Educator</h1>
      <div class="status-bar">
        VLM Status: <span :class="vlmStatus">{{ vlmStatus }}</span>
      </div>
    </header>

    <main>
      <div class="canvas-area">
        <!-- [MODIFIED] Placeholder for future CityCanvas.vue component -->
        <v-stage :config="stageConfig">
          <v-layer>
            <v-text :config="{ text: 'Canvas Initialized - Ready to Build', x: 20, y: 20 }" />
          </v-layer>
        </v-stage>
      </div>

      <aside class="sidebar">
        <div class="dashboard">
          <h2>Sustainability Dashboard</h2>
          <div class="stat-bar">
            <label>Happiness</label>
            <div class="progress-bg"><div class="progress-fill" :style="{ width: '50%' }"></div></div>
          </div>
          <div class="stat-bar">
            <label>Production</label>
            <div class="progress-bg"><div class="progress-fill" :style="{ width: '50%' }"></div></div>
          </div>
        </div>

        <button class="scan-btn" @click="checkHealth">Check Backend Connection</button>
      </aside>
    </main>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import axios from 'axios'

const vlmStatus = ref('Checking...')
const stageConfig = ref({
  width: 800,
  height: 600
})

const checkHealth = async () => {
  try {
    const res = await axios.get('/api/health')
    if (res.data.status === 'healthy') {
      vlmStatus.value = 'Connected'
    }
  } catch (e) {
    vlmStatus.value = 'Disconnected'
  }
}

onMounted(() => {
  checkHealth()
})
</script>

<style lang="scss">
body {
  margin: 0;
  font-family: sans-serif;
  background: #1a1a1a;
  color: white;
}

.app-container {
  display: flex;
  flex-direction: column;
  height: 100vh;
}

header {
  padding: 1rem;
  display: flex;
  justify-content: space-between;
  align-items: center;
  background: #2c3e50;
}

main {
  display: flex;
  flex: 1;
}

.canvas-area {
  flex: 1;
  background: #333;
  display: flex;
  justify-content: center;
  align-items: center;
}

.sidebar {
  width: 300px;
  background: #2c2c2c;
  padding: 1rem;
  display: flex;
  flex-direction: column;
  gap: 2rem;
}

.stat-bar {
  margin-bottom: 1rem;
  .progress-bg {
    height: 10px;
    background: #444;
    border-radius: 5px;
    overflow: hidden;
  }
  .progress-fill {
    height: 100%;
    background: #4caf50;
    transition: width 0.3s ease;
  }
}

.scan-btn {
  padding: 1rem;
  background: #3498db;
  border: none;
  color: white;
  font-weight: bold;
  cursor: pointer;
  &:hover { background: #2980b9; }
}

.Connected { color: #4caf50; }
.Disconnected { color: #f44336; }
</style>