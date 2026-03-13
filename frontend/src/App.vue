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
        <CityCanvas
          v-model:buildings="cityState.buildings"
          @change="persistBuildings"
        />
      </div>

      <aside class="sidebar">
        <div class="dashboard" :class="{ stale: cityState.stats.is_stale }">
          <h2>Sustainability Dashboard</h2>

          <div class="stat-bar" v-for="(val, key) in filteredStats" :key="key">
            <label>{{ formatLabel(key) }}</label>
            <div class="progress-bg">
              <div class="progress-fill" :style="{ width: val + '%' }"></div>
            </div>
          </div>

          <p v-if="cityState.stats.is_stale" class="stale-note">
            Layout changed. Scan required to update data.
          </p>
        </div>

        <div class="presence-check">
          <h3>Requirements</h3>
          <ul>
            <li :class="{ met: counts.house >= 2 }">2 Houses ({{ counts.house }}/2)</li>
            <li :class="{ met: counts.factory >= 1 }">1 Factory ({{ counts.factory }}/1)</li>
            <li :class="{ met: counts.energy >= 1 }">1 Energy Source ({{ counts.energy }}/1)</li>
          </ul>
        </div>

        <button
          class="scan-btn"
          :disabled="!canScan"
          @click="startScan"
        >
          {{ isScanning ? 'Vision Scanning...' : 'Perform Vision Scan' }}
        </button>
      </aside>
    </main>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, computed } from 'vue'
import axios from 'axios'
import CityCanvas from './components/CityCanvas.vue'

const vlmStatus = ref('Checking...')
const isScanning = ref(false)
const cityState = reactive({
  buildings: [],
  stats: {
    happiness: 50,
    production: 0,
    is_stale: true
  }
})

const counts = computed(() => {
  const c = { house: 0, factory: 0, energy: 0 }
  cityState.buildings.forEach(b => {
    if (b.type === 'house') c.house++
    else if (b.type === 'factory') c.factory++
    else if (b.type === 'solar' || b.type === 'nuclear') c.energy++
  })
  return c
})

const canScan = computed(() => {
  return counts.value.house >= 2 && counts.value.factory >= 1 && counts.value.energy >= 1 && !isScanning.value
})

const filteredStats = computed(() => {
  const { is_stale, ...rest } = cityState.stats
  return rest
})

const formatLabel = (str) => str.charAt(0).toUpperCase() + str.slice(1).replace('_', ' ')

const checkHealth = async () => {
  try {
    const res = await axios.get('/api/health')
    if (res.data.status === 'healthy') vlmStatus.value = 'Connected'
  } catch (e) {
    vlmStatus.value = 'Disconnected'
  }
}

const fetchState = async () => {
  try {
    const res = await axios.get('/api/state')
    cityState.buildings = res.data.buildings
    cityState.stats = res.data.stats
  } catch (e) {
    console.error("Failed to fetch state")
  }
}

const persistBuildings = async () => {
  cityState.stats.is_stale = true
  try {
    await axios.post('/api/buildings', cityState.buildings)
  } catch (e) {
    console.error("Failed to persist buildings")
  }
}

const startScan = async () => {
  isScanning.value = true
  // In future: Capture canvas dataURL here
  try {
    await axios.post('/api/scan')
    // Placeholder logic for now
    setTimeout(() => { isScanning.value = false }, 2000)
  } catch (e) {
    isScanning.value = false
  }
}

onMounted(() => {
  checkHealth()
  fetchState()
})
</script>

<style lang="scss">
body {
  margin: 0;
  font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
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
  border-bottom: 2px solid #34495e;
}

main {
  display: flex;
  flex: 1;
  overflow: hidden;
}

.canvas-area {
  flex: 1;
  background: #222;
  position: relative;
}

.sidebar {
  width: 320px;
  background: #2c2c2c;
  padding: 1.5rem;
  display: flex;
  flex-direction: column;
  gap: 2rem;
  border-left: 1px solid #444;
}

.dashboard {
  transition: opacity 0.3s ease;
  &.stale { opacity: 0.6; }

  h2 { font-size: 1.2rem; margin-bottom: 1.5rem; color: #3498db; }

  .stale-note {
    font-size: 0.8rem;
    color: #e67e22;
    font-style: italic;
    margin-top: 10px;
  }
}

.stat-bar {
  margin-bottom: 1rem;
  label { display: block; font-size: 0.9rem; margin-bottom: 5px; color: #ccc; }
  .progress-bg {
    height: 8px;
    background: #444;
    border-radius: 4px;
    overflow: hidden;
  }
  .progress-fill {
    height: 100%;
    background: #2ecc71;
    transition: width 0.5s cubic-bezier(0.175, 0.885, 0.32, 1.275);
  }
}

.presence-check {
  background: #1e1e1e;
  padding: 1rem;
  border-radius: 8px;
  h3 { font-size: 1rem; margin-top: 0; margin-bottom: 0.5rem; }
  ul {
    list-style: none;
    padding: 0;
    margin: 0;
    font-size: 0.9rem;
    li {
      color: #666;
      &.met { color: #2ecc71; }
      &:before { content: '• '; }
    }
  }
}

.scan-btn {
  padding: 1.2rem;
  background: #27ae60;
  border: none;
  color: white;
  font-weight: bold;
  font-size: 1rem;
  border-radius: 4px;
  cursor: pointer;
  transition: background 0.2s;

  &:hover:not(:disabled) { background: #2ecc71; }
  &:disabled {
    background: #7f8c8d;
    cursor: not-allowed;
    opacity: 0.5;
  }
}

.Connected { color: #2ecc71; font-weight: bold; }
.Disconnected { color: #e74c3c; font-weight: bold; }
</style>