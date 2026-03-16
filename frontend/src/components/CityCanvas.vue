<template>
  <div class="canvas-container" ref="container">
    <v-stage
      ref="stageRef"
      :config="stageConfig"
      @mousedown="handleStageMouseDown"
      @touchstart="handleStageMouseDown"
      @contextmenu="handleContextMenu"
    >
      <v-layer>
        <!-- Background -->
        <v-rect :config="{ width: stageConfig.width, height: stageConfig.height, fill: '#1a1a1a' }" />

        <!-- Spatial Grid -->
        <v-group ref="gridGroup">
          <v-line v-for="x in horizontalLines" :key="'h' + x" :config="{ points: [x, 0, x, stageConfig.height], stroke: '#222', strokeWidth: 1 }" />
          <v-line v-for="y in verticalLines" :key="'v' + y" :config="{ points: [0, y, stageConfig.width, y], stroke: '#222', strokeWidth: 1 }" />
        </v-group>

        <!-- Environment Markers: SUN with Light Rays for VLM Guidance -->
        <v-group :config="{ x: stageConfig.width / 2, y: 50 }">
          <!-- Guiding Rays (Low opacity for VLM attention mapping) -->
          <v-line v-for="i in 7" :key="i" :config="{
            points: [0, 0, (i - 4) * 300, 1000],
            stroke: 'rgba(241, 196, 15, 0.07)',
            strokeWidth: 60
          }" />
          <v-circle :config="{ radius: 30, fill: '#f1c40f', shadowBlur: 30, shadowColor: '#f39c12' }" />
          <v-text :config="{ text: 'SUN', x: -14, y: 35, fill: 'white', fontSize: 14, fontStyle: 'bold' }" />
        </v-group>

        <!-- Buildings -->
        <v-group
          v-for="item in buildings"
          :key="item.id"
          :config="{
            x: item.x,
            y: item.y,
            rotation: item.rotation,
            draggable: true,
            id: item.id
          }"
          @dragend="handleDragEnd($event, item)"
          @transformend="handleTransformEnd($event, item)"
          @click="selectedId = item.id"
        >
          <!-- Building Base with Dynamic Shadow -->
          <v-image v-if="buildingImages[item.type]" :config="getBuildingConfig(item)" />
          
          <!-- Fallback if image hasn't loaded yet -->
          <v-rect v-else :config="{ width: 44, height: 44, fill: '#333', x: -22, y: -22 }" />

          <!-- Orientation Anchor (Triangle) -->
          <v-group :config="{ y: -20 }">
             <!-- <v-rect :config="getAnchorConfig(item)" /> -->
             <v-text :config="{
               text: '▲',
               x: -12.5,
               y: -20,
               fill: '#fff',
               fontSize: 25,
             }" />
          </v-group>

          <v-text :config="{
            text: item.type.toUpperCase(),
            x: -20,
            y: 28,
            fill: '#888',
            fontSize: 9,
            fontStyle: 'bold'
          }" />
        </v-group>

        <v-transformer
          ref="transformer"
          :config="{ rotateEnabled: true, enabledAnchors: [], borderStroke: '#2ecc71', anchorStroke: '#2ecc71' }"
        />
      </v-layer>
    </v-stage>

    <div v-if="showMenu" class="context-menu" :style="{ top: menuPosition.y + 'px', left: menuPosition.x + 'px' }">
      <div v-if="selectedId" class="menu-item delete" @click="deleteSelected">🗑 Delete Building</div>
      <div v-else class="menu-item disabled">No building selected</div>
      <div class="menu-divider"></div>
      <div class="menu-item" @click="showMenu = false">Close</div>
    </div>

    <div class="controls">
      <div class="add-section">
        <button v-for="t in types" :key="t" @click="addBuilding(t)" :class="t">+ {{ t }}</button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, onUnmounted, watch, computed } from 'vue'

const props = defineProps(['buildings'])
const emit = defineEmits(['update:buildings', 'change'])

const buildingImages = reactive({
  house: null,
  factory: null,
  solar: null,
  nuclear: null,
  park: null
})

const container = ref(null)
const stageRef = ref(null)
const transformer = ref(null)
const selectedId = ref(null)
const showMenu = ref(false)
const menuPosition = reactive({ x: 0, y: 0 })

const stageConfig = reactive({ width: 800, height: 600 })
const gridSpacing = 50

const horizontalLines = computed(() => {
  const lines = []; for (let i = 0; i <= stageConfig.width; i += gridSpacing) lines.push(i); return lines
})
const verticalLines = computed(() => {
  const lines = []; for (let i = 0; i <= stageConfig.height; i += gridSpacing) lines.push(i); return lines
})

const types = ['house', 'factory', 'solar', 'nuclear', 'park']

// CALCULATE DYNAMIC SHADOW
// This ensures the shadow always points away from the Sun (top center)
// even when the building group itself is rotated.
const getDynamicShadow = (item) => {
  const sunX = stageConfig.width / 2
  const sunY = 50
  
  // 1. Angle from sun to item
  const angleToSun = Math.atan2(item.y - sunY, item.x - sunX)
  
  // 2. Fixed shadow length
  const dist = 15
  
  // 3. Global offset (where shadow should be on screen)
  const globalX = Math.cos(angleToSun) * dist
  const globalY = Math.sin(angleToSun) * dist
  
  // 4. Reverse the building's rotation to keep shadow global
  const rotationRad = (item.rotation * Math.PI) / 180
  
  return {
    shadowColor: '#000000',
    shadowOpacity: 0.8,
    shadowBlur: 0, // Hard edges are better for VLM recognition
    shadowOffset: {
      x: globalX * Math.cos(-rotationRad) - globalY * Math.sin(-rotationRad),
      y: globalX * Math.sin(-rotationRad) + globalY * Math.cos(-rotationRad)
    }
  }
}

const loadImages = () => {
  const sources = {
    house: '/images/house.svg',
    factory: '/images/factory.svg',
    solar: '/images/solarpanel.svg',
    nuclear: '/images/powerplant.svg',
    park: '/images/park.svg'
  }

  for (const [key, src] of Object.entries(sources)) {
    const img = new window.Image()
    img.src = src
    img.onload = () => {
      buildingImages[key] = img
    }
  }
}

const getBuildingConfig = (item) => {
  const colors = { house: '#2980b9', factory: '#34495e', solar: '#f1c40f', nuclear: '#8e44ad', park: '#27ae60' }
  const shadow = getDynamicShadow(item)
  
  return {
    image: buildingImages[item.type],
    width: 50,
    height: 50,
    x: -25, // Center the image on the group origin
    y: -25,
    ...shadow
  }
}

const getAnchorConfig = (item) => ({
  width: 44, height: 8, fill: item.type === 'solar' ? '#2980b9' : '#ffffff', x: -22, y: 0, stroke: '#000', strokeWidth: 1
})

const getCapture = () => {
  if (!stageRef.value) return null
  selectedId.value = null
  showMenu.value = false
  updateTransformer()
  const stage = stageRef.value.getStage()
  return stage.toDataURL({ pixelRatio: 1, mimeType: 'image/jpeg', quality: 0.8 })
}

defineExpose({ getCapture })

const addBuilding = (type) => {
  const newBuilding = { id: 'b-' + Math.random().toString(36).substr(2, 5), type, x: 200 + Math.random() * 400, y: 200 + Math.random() * 300, rotation: 0 }
  emit('update:buildings', [...props.buildings, newBuilding]); emit('change')
}

const deleteSelected = () => {
  if (!selectedId.value) return
  emit('update:buildings', props.buildings.filter(b => b.id !== selectedId.value))
  selectedId.value = null; showMenu.value = false; emit('change')
}

const handleDragEnd = (e, item) => { item.x = e.target.x(); item.y = e.target.y(); emit('change') }
const handleTransformEnd = (e, item) => { item.rotation = e.target.rotation(); emit('change') }

const handleStageMouseDown = (e) => {
  showMenu.value = false
  if (e.target === e.target.getStage() || e.target.attrs.fill === '#1a1a1a') {
    selectedId.value = null; updateTransformer(); return
  }
  let node = e.target
  while (node && !node.id()) node = node.getParent()
  if (node) { selectedId.value = node.id(); updateTransformer() }
}

const handleContextMenu = (e) => {
  e.evt.preventDefault()
  const stage = stageRef.value.getStage()
  const pos = stage.getPointerPosition()
  menuPosition.x = pos.x; menuPosition.y = pos.y; showMenu.value = true
}

const updateTransformer = () => {
  const t = transformer.value.getNode()
  const selectedNode = t.getStage().findOne('#' + selectedId.value)
  t.nodes(selectedNode ? [selectedNode] : [])
}

onMounted(() => {
  if (container.value) { stageConfig.width = container.value.offsetWidth; stageConfig.height = container.value.offsetHeight }
  window.addEventListener('keydown', (e) => { if ((e.key === 'Delete') && selectedId.value) deleteSelected() })
  loadImages()
})

watch(selectedId, () => updateTransformer())
</script>

<style scoped lang="scss">
.canvas-container { width: 100%; height: 100%; position: relative; background: #111; overflow: hidden; }
.context-menu {
  position: absolute; background: #2c3e50; border: 1px solid #444; border-radius: 4px; padding: 5px 0; z-index: 1000; min-width: 150px;
  .menu-item { padding: 8px 15px; font-size: 13px; color: #ecf0f1; cursor: pointer; &:hover { background: #34495e; } &.delete { color: #e74c3c; font-weight: bold; } }
  .menu-divider { height: 1px; background: #444; margin: 5px 0; }
}
.controls {
  position: absolute; top: 10px; left: 10px; display: flex; flex-direction: column; gap: 20px; z-index: 10;
  button {
    background: #333; color: white; border: 1px solid #555; padding: 8px 12px; cursor: pointer; font-size: 11px; font-weight: bold; border-radius: 4px;
    &.house { border-left: 4px solid #2980b9; } &.factory { border-left: 4px solid #34495e; } &.solar { border-left: 4px solid #f1c40f; } &.nuclear { border-left: 4px solid #8e44ad; } &.park { border-left: 4px solid #27ae60; }
  }
}
</style>