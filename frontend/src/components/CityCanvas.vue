<template>
  <div class="canvas-container" ref="container">
    <v-stage
      ref="stageRef"
      :config="stageConfig"
      @mousedown="handleStageMouseDown"
      @touchstart="handleStageMouseDown"
    >
      <v-layer>
        <!-- Sun Reference Icon -->
        <v-group :config="{ x: stageConfig.width / 2, y: 40 }">
          <v-circle :config="{ radius: 20, fill: 'yellow', shadowBlur: 10, shadowColor: 'orange' }" />
          <v-text :config="{ text: 'SUN', x: -12, y: 25, fill: 'white', fontSize: 12, fontStyle: 'bold' }" />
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
          <v-rect :config="getBuildingConfig(item)" />
          <v-rect :config="getAnchorConfig(item)" />
          <v-text :config="{
            text: item.type.toUpperCase(),
            x: -20,
            y: 25,
            fill: '#ccc',
            fontSize: 10
          }" />
        </v-group>

        <v-transformer ref="transformer" />
      </v-layer>
    </v-stage>

    <div class="controls">
      <button v-for="t in types" :key="t" @click="addBuilding(t)">+ Add {{ t }}</button>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'

const props = defineProps(['buildings'])
const emit = defineEmits(['update:buildings', 'change'])

const container = ref(null)
const stageRef = ref(null)
const transformer = ref(null)
const selectedId = ref(null)

const stageConfig = reactive({
  width: 800,
  height: 600
})

const types = ['house', 'factory', 'solar', 'nuclear', 'park']

// [MODIFIED] Exposed method for App.vue to capture the canvas image
const getCapture = () => {
  if (!stageRef.value) return null
  // Deselect before capture for a clean image
  selectedId.value = null
  updateTransformer()

  const stage = stageRef.value.getStage()
  return stage.toDataURL({ pixelRatio: 1 })
}

defineExpose({ getCapture })

const getBuildingConfig = (item) => {
  const colors = {
    house: '#3498db',
    factory: '#7f8c8d',
    solar: '#f1c40f',
    nuclear: '#9b59b6',
    park: '#2ecc71'
  }
  return {
    width: 40,
    height: 40,
    fill: colors[item.type] || '#fff',
    x: -20,
    y: -20,
    stroke: 'white',
    strokeWidth: 2
  }
}

const getAnchorConfig = (item) => {
  return {
    width: 40,
    height: 6,
    fill: '#fff',
    x: -20,
    y: -20,
  }
}

const addBuilding = (type) => {
  const newBuilding = {
    id: Math.random().toString(36).substr(2, 9),
    type,
    x: stageConfig.width / 2,
    y: stageConfig.height / 2,
    rotation: 0
  }
  const updated = [...props.buildings, newBuilding]
  emit('update:buildings', updated)
  emit('change')
}

const handleDragEnd = (e, item) => {
  item.x = e.target.x()
  item.y = e.target.y()
  emit('change')
}

const handleTransformEnd = (e, item) => {
  item.rotation = e.target.rotation()
  emit('change')
}

const handleStageMouseDown = (e) => {
  if (e.target === e.target.getStage()) {
    selectedId.value = null
    updateTransformer()
    return
  }
  const clickedOnTransformer = e.target.getParent().className === 'Transformer'
  if (clickedOnTransformer) return

  const name = e.target.getParent().id()
  selectedId.value = name
  updateTransformer()
}

const updateTransformer = () => {
  const t = transformer.value.getNode()
  const stage = t.getStage()
  const selectedNode = stage.findOne('#' + selectedId.value)

  if (selectedNode === t.node()) return
  if (selectedNode) {
    t.nodes([selectedNode])
  } else {
    t.nodes([])
  }
}

onMounted(() => {
  if (container.value) {
    stageConfig.width = container.value.offsetWidth
    stageConfig.height = container.value.offsetHeight
  }
})
</script>

<style scoped lang="scss">
.canvas-container {
  width: 100%;
  height: 100%;
  position: relative;
  overflow: hidden;
}

.controls {
  position: absolute;
  bottom: 10px;
  left: 10px;
  display: flex;
  gap: 5px;

  button {
    background: #444;
    color: white;
    border: 1px solid #666;
    padding: 5px 10px;
    cursor: pointer;
    font-size: 12px;
    &:hover { background: #555; }
  }
}
</style>