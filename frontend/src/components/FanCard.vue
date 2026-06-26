<template>
  <div
    class="rounded-2xl p-6 shadow-lg transition-all duration-300"
    :class="device.online ? 'bg-white' : 'bg-gray-100 opacity-60'"
  >
    <!-- 電扇圖示 + 開關 -->
    <div class="flex items-center justify-between mb-4">
      <div class="flex items-center gap-3">
        <div
          class="w-12 h-12 rounded-full flex items-center justify-center transition-colors duration-300"
          :class="isOn ? 'bg-blue-100' : 'bg-gray-200'"
        >
          <!-- 電扇 icon -->
          <svg xmlns="http://www.w3.org/2000/svg" class="w-7 h-7 transition-colors duration-300"
            :class="isOn ? 'text-blue-400' : 'text-gray-400'"
            viewBox="0 0 24 24" fill="currentColor">
            <path d="M12 11c-1.1 0-2 .9-2 2s.9 2 2 2 2-.9 2-2-.9-2-2-2zm5.07-1.06A5.93 5.93 0 0 0 14 4.07V2h-4v2.07a5.93 5.93 0 0 0-3.07 5.87L4 12l2.93 2.06A5.93 5.93 0 0 0 10 19.93V22h4v-2.07a5.93 5.93 0 0 0 3.07-5.87L20 12l-2.93-2.06z"/>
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
        :class="isOn ? 'bg-blue-400' : 'bg-gray-300'"
      >
        <span
          class="absolute top-0.5 left-0.5 w-5 h-5 bg-white rounded-full shadow transition-transform duration-300"
          :class="isOn ? 'translate-x-6' : 'translate-x-0'"
        />
      </button>
    </div>

    <!-- 狀態標籤 -->
    <div class="flex items-center gap-2 mb-4">
      <span class="w-2 h-2 rounded-full" :class="device.online ? 'bg-green-400' : 'bg-gray-300'" />
      <span class="text-xs text-gray-500">
        {{ device.online ? (isOn ? '開啟' : '關閉') : '離線' }}
      </span>
    </div>

    <!-- 風速 + 擺頭 (開機時顯示) -->
    <div v-if="device.online && isOn" class="space-y-3">
      <!-- 風速 1-4 -->
      <div>
        <span class="text-xs text-gray-500 block mb-2">風速</span>
        <div class="flex gap-2">
          <button
            v-for="lv in [1, 2, 3, 4]"
            :key="lv"
            @click="applySpeed(lv)"
            class="flex-1 py-1.5 text-sm rounded-lg border transition-colors font-medium"
            :class="localSpeed === lv
              ? 'bg-blue-400 text-white border-blue-400'
              : 'border-gray-200 text-gray-500 hover:border-blue-300'"
          >
            {{ lv }}
          </button>
        </div>
      </div>

      <!-- 擺頭 -->
      <div class="flex items-center justify-between">
        <span class="text-xs text-gray-500">擺頭</span>
        <button
          @click="toggleOscillate"
          class="relative w-10 h-5 rounded-full transition-colors duration-300 focus:outline-none"
          :class="localOscillate ? 'bg-blue-400' : 'bg-gray-300'"
        >
          <span
            class="absolute top-0.5 left-0.5 w-4 h-4 bg-white rounded-full shadow transition-transform duration-300"
            :class="localOscillate ? 'translate-x-5' : 'translate-x-0'"
          />
        </button>
      </div>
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
  speed: [id: string, value: number]
  oscillate: [id: string, on: boolean]
  remove: [id: string]
}>()

const powerLoading = ref(false)
const localSpeed = ref(props.device.speed ?? 1)
const localOscillate = ref(props.device.oscillate ?? false)

const isOn = computed(() => props.device.power === 'on')

watch(() => props.device.speed, (v) => { localSpeed.value = v })
watch(() => props.device.oscillate, (v) => { localOscillate.value = v })

function togglePower() {
  powerLoading.value = true
  emit('power', props.device.id, !isOn.value)
  setTimeout(() => { powerLoading.value = false }, 500)
}

function applySpeed(lv: number) {
  localSpeed.value = lv
  emit('speed', props.device.id, lv)
}

function toggleOscillate() {
  localOscillate.value = !localOscillate.value
  emit('oscillate', props.device.id, localOscillate.value)
}
</script>
