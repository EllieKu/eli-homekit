<template>
  <div
    class="rounded-2xl p-6 shadow-lg transition-all duration-300"
    :class="device.online ? 'bg-white' : 'bg-gray-100 opacity-60'"
  >
    <!-- 燈泡圖示 -->
    <div class="flex items-center justify-between mb-4">
      <div class="flex items-center gap-3">
        <div
          class="w-12 h-12 rounded-full flex items-center justify-center transition-colors duration-300"
          :class="isOn ? 'bg-yellow-100' : 'bg-gray-200'"
        >
          <svg
            xmlns="http://www.w3.org/2000/svg"
            class="w-7 h-7 transition-colors duration-300"
            :class="isOn ? 'text-yellow-400' : 'text-gray-400'"
            viewBox="0 0 24 24"
            fill="currentColor"
          >
            <path d="M9 21c0 .55.45 1 1 1h4c.55 0 1-.45 1-1v-1H9v1zm3-19C8.14 2 5 5.14 5 9c0 2.38 1.19 4.47 3 5.74V17c0 .55.45 1 1 1h6c.55 0 1-.45 1-1v-2.26c1.81-1.27 3-3.36 3-5.74 0-3.86-3.14-7-7-7z"/>
          </svg>
        </div>
        <div>
          <h3 class="font-semibold text-gray-800 text-base">{{ device.name }}</h3>
          <p class="text-xs text-gray-400">{{ device.ip }}</p>
        </div>
      </div>

      <!-- 開關按鈕 -->
      <button
        @click="togglePower"
        :disabled="!device.online || powerLoading"
        class="relative w-12 h-6 rounded-full transition-colors duration-300 focus:outline-none disabled:opacity-40 disabled:cursor-not-allowed"
        :class="isOn ? 'bg-yellow-400' : 'bg-gray-300'"
      >
        <span
          class="absolute top-0.5 left-0.5 w-5 h-5 bg-white rounded-full shadow transition-transform duration-300"
          :class="isOn ? 'translate-x-6' : 'translate-x-0'"
        />
      </button>
    </div>

    <!-- 狀態標籤 -->
    <div class="flex items-center gap-2 mb-4">
      <span
        class="w-2 h-2 rounded-full"
        :class="device.online ? 'bg-green-400' : 'bg-gray-300'"
      />
      <span class="text-xs text-gray-500">
        {{ device.online ? (isOn ? '開啟' : '關閉') : '離線' }}
      </span>
    </div>

    <!-- 亮度滑桿 -->
    <div v-if="device.online && isOn">
      <div class="flex items-center justify-between mb-1">
        <span class="text-xs text-gray-500">亮度</span>
        <span class="text-xs font-medium text-gray-700">{{ localBrightness }}%</span>
      </div>
      <input
        type="range"
        min="1"
        max="100"
        v-model.number="localBrightness"
        @change="applyBrightness"
        class="w-full h-2 rounded-full accent-yellow-400 cursor-pointer"
      />
    </div>

    <!-- 刪除按鈕 -->
    <button
      @click="$emit('remove', device.id)"
      class="mt-4 text-xs text-red-400 hover:text-red-600 transition-colors"
    >
      移除設備
    </button>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, watch } from 'vue'
import type { DeviceStatus } from '@/api/devices'

const props = defineProps<{ device: DeviceStatus }>()
const emit = defineEmits<{
  power: [id: string, on: boolean]
  brightness: [id: string, value: number]
  remove: [id: string]
}>()

const powerLoading = ref(false)
const localBrightness = ref(props.device.brightness ?? 50)

const isOn = computed(() => props.device.power === 'on')

watch(
  () => props.device.brightness,
  (v) => { localBrightness.value = v },
)

async function togglePower() {
  powerLoading.value = true
  emit('power', props.device.id, !isOn.value)
  setTimeout(() => { powerLoading.value = false }, 500)
}

function applyBrightness() {
  emit('brightness', props.device.id, localBrightness.value)
}
</script>
