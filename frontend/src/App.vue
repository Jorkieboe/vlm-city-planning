<template>
  <div class="app-container">
    <header>
      <h1>VLM City Planning Educator</h1>
      <div class="header-actions">
        <button class="reset-btn" @click="resetCity">Reset City & History</button>
        <div class="status-bar">
          VLM Status: <span :class="vlmStatus">{{ vlmStatus }}</span>
        </div>
      </div>
    </header>

    <main>
      <div class="canvas-area">
        <CityCanvas
          ref="canvasRef"
          v-model:buildings="cityState.buildings"
          @change="persistBuildings"
        />

        <div v-if="isScanning" class="scan-overlay">
          <div class="pulse"></div>
          <p>VLM ANALYZING SPATIAL RELATIONSHIPS...</p>
        </div>
      </div>

      <aside class="sidebar">
        <div class="dashboard" :class="{ stale: cityState.stats.is_stale }">
          <h2>Sustainability Dashboard</h2>

          <div class="stat-bar" v-for="(val, key) in filteredStats" :key="key">
            <label>{{ formatLabel(key) }}</label>
            <div class="progress-bg">
              <div class="progress-fill" :style="{ width: val + '%', background: getBarColor(key, val) }"></div>
            </div>
          </div>

          <p v-if="cityState.stats.is_stale" class="stale-note">
            Layout changed. Scan required to update data.
          </p>
        </div>

        <div class="critique-panel" v-if="latestCritique">
          <h3>Planning Review</h3>
          <p>{{ latestCritique }}</p>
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
const latestCritique = ref('')
const canvasRef = ref(null)

const cityState = reactive({
  buildings: [],
  stats: {
    happiness: 50,
    production: 0,
    energy_generation: 0,
    energy_consumption: 0,
    pollution: 0,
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

const formatLabel = (str) => str.charAt(0).toUpperCase() + str.slice(1).replace(/_/g, ' ')

const getBarColor = (key, val) => {
  if (key === 'pollution' || key === 'energy_consumption') {
    return val > 70 ? '#e74c3c' : '#f1c40f'
  }
  return val > 70 ? '#2ecc71' : '#3498db'
}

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

const resetCity = async () => {
  if (!confirm("Are you sure you want to clear the city and all VLM memory?")) return
  try {
    const res = await axios.post('/api/reset')
    cityState.buildings = res.data.buildings
    cityState.stats = res.data.stats
    latestCritique.value = ""
  } catch (e) {
    console.error("Reset failed", e)
  }
}

const startScan = async () => {
  if (!canvasRef.value) return

  isScanning.value = true
  const dataUrl = canvasRef.value.getCapture()
  const base64 = dataUrl.split(',')[1]

  try {
    const res = await axios.post('/api/scan', {
      image: base64,
      buildings: cityState.buildings
    })
    cityState.stats = res.data.stats
    latestCritique.value = res.data.critique
  } catch (e) {
    console.error("Scan failed", e)
    latestCritique.value = "Error connecting to VLM backend."
  } finally {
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

  .header-actions {
    display: flex;
    align-items: center;
    gap: 1.5rem;
  }
}

.reset-btn {
  background: #c0392b;
  color: white;
  border: none;
  padding: 0.5rem 1rem;
  border-radius: 4px;
  cursor: pointer;
  font-size: 0.8rem;
  font-weight: bold;
  &:hover { background: #e74c3c; }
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

.scan-overlay {
  position: absolute;
  top: 0; left: 0; right: 0; bottom: 0;
  background: rgba(0,0,0,0.7);
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  z-index: 100;

  .pulse {
    width: 100px;
    height: 100px;
    border: 4px solid #2ecc71;
    border-radius: 50%;
    animation: pulse 1.5s infinite;
  }

  p { margin-top: 20px; font-weight: bold; color: #2ecc71; letter-spacing: 1px; }
}

@keyframes pulse {
  0% { transform: scale(0.8); opacity: 0.5; }
  50% { transform: scale(1.1); opacity: 1; }
  100% { transform: scale(0.8); opacity: 0.5; }
}

.sidebar {
  width: 320px;
  background: #2c2c2c;
  padding: 1.5rem;
  display: flex;
  flex-direction: column;
  gap: 1.5rem;
  border-left: 1px solid #444;
  overflow-y: auto;
}

.dashboard {
  transition: opacity 0.3s ease;
  &.stale { opacity: 0.6; }

  h2 { font-size: 1.1rem; margin-bottom: 1rem; color: #3498db; }

  .stale-note {
    font-size: 0.8rem;
    color: #e67e22;
    font-style: italic;
    margin-top: 10px;
  }
}

.stat-bar {
  margin-bottom: 0.8rem;
  label { display: block; font-size: 0.8rem; margin-bottom: 3px; color: #ccc; }
  .progress-bg {
    height: 8px;
    background: #444;
    border-radius: 4px;
    overflow: hidden;
  }
  .progress-fill {
    height: 100%;
    transition: width 0.5s ease-in-out;
  }
}

.critique-panel {
  background: #1a3a3a;
  border-left: 4px solid #2ecc71;
  padding: 1rem;
  border-radius: 4px;
  h3 { font-size: 0.9rem; margin-top: 0; color: #2ecc71; }
  p { font-size: 0.85rem; line-height: 1.4; margin: 0; color: #ddd; }
}

.presence-check {
  background: #1e1e1e;
  padding: 1rem;
  border-radius: 8px;
  h3 { font-size: 0.9rem; margin-top: 0; margin-bottom: 0.5rem; }
  ul {
    list-style: none;
    padding: 0;
    margin: 0;
    font-size: 0.85rem;
    li {
      color: #666;
      margin-bottom: 4px;
      &.met { color: #2ecc71; }
      &:before { content: '• '; }
    }
  }
}

.scan-btn {
  padding: 1rem;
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