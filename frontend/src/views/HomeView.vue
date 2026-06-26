<template>
  <div class="min-h-screen bg-gray-50 p-6">
    <div class="max-w-4xl mx-auto">
      <!-- 標題列 -->
      <div class="flex items-center justify-between mb-8">
        <div>
          <h1 class="text-2xl font-bold text-gray-800">HomeKit 控制面板</h1>
          <p class="text-sm text-gray-400 mt-1">{{ devices.length }} 個設備</p>
        </div>
        <button
          @click="showAddModal = true"
          class="px-4 py-2 text-sm bg-yellow-400 text-white rounded-lg hover:bg-yellow-500 transition-colors"
        >
          + 新增設備
        </button>
      </div>

      <!-- 錯誤訊息 -->
      <div v-if="store.error" class="mb-6 p-4 bg-red-50 border border-red-200 rounded-lg text-red-600 text-sm">
        {{ store.error }}
      </div>

      <!-- 載入中 -->
      <div v-if="store.loading && devices.length === 0" class="flex justify-center py-20">
        <div class="w-8 h-8 border-4 border-yellow-400 border-t-transparent rounded-full animate-spin" />
      </div>

      <!-- 設備卡片格 -->
      <div v-else-if="devices.length > 0" class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
        <template v-for="device in devices" :key="device.id">
          <FanCard
            v-if="device.type === 'fan'"
            :device="device"
            @power="store.setPower"
            @speed="store.setSpeed"
            @oscillate="store.setOscillate"
            @remove="store.removeDevice"
          />
          <LightCard
            v-else
            :device="device"
            @power="store.setPower"
            @brightness="store.setBrightness"
            @remove="store.removeDevice"
          />
        </template>
      </div>

      <!-- 空狀態 -->
      <div v-else class="text-center py-20 text-gray-400">
        <svg xmlns="http://www.w3.org/2000/svg" class="w-16 h-16 mx-auto mb-4 opacity-30" viewBox="0 0 24 24" fill="currentColor">
          <path d="M9 21c0 .55.45 1 1 1h4c.55 0 1-.45 1-1v-1H9v1zm3-19C8.14 2 5 5.14 5 9c0 2.38 1.19 4.47 3 5.74V17c0 .55.45 1 1 1h6c.55 0 1-.45 1-1v-2.26c1.81-1.27 3-3.36 3-5.74 0-3.86-3.14-7-7-7z"/>
        </svg>
        <p class="text-lg font-medium">尚無設備</p>
        <p class="text-sm mt-1">點選「新增設備」開始使用</p>
      </div>
    </div>

    <!-- 新增設備 Modal -->
    <Teleport to="body">
      <div
        v-if="showAddModal"
        class="fixed inset-0 bg-black/40 flex items-center justify-center z-50"
        @click.self="showAddModal = false"
      >
        <div class="bg-white rounded-2xl p-6 w-80 shadow-xl">
          <h2 class="text-lg font-semibold text-gray-800 mb-4">新增設備</h2>
          <div class="space-y-3">
            <!-- 類型選擇 -->
            <div>
              <label class="text-xs text-gray-500 block mb-1">裝置類型</label>
              <div class="flex gap-2">
                <button
                  @click="addForm.type = 'light'"
                  class="flex-1 py-2 text-sm rounded-lg border transition-colors"
                  :class="addForm.type === 'light' ? 'bg-yellow-400 text-white border-yellow-400' : 'border-gray-200 text-gray-500'"
                >
                  燈泡
                </button>
                <button
                  @click="addForm.type = 'fan'"
                  class="flex-1 py-2 text-sm rounded-lg border transition-colors"
                  :class="addForm.type === 'fan' ? 'bg-blue-400 text-white border-blue-400' : 'border-gray-200 text-gray-500'"
                >
                  電扇
                </button>
              </div>
            </div>

            <div>
              <label class="text-xs text-gray-500 block mb-1">名稱</label>
              <input
                v-model="addForm.name"
                placeholder="例：客廳電扇"
                class="w-full border border-gray-200 rounded-lg px-3 py-2 text-sm focus:outline-none focus:border-yellow-400"
              />
            </div>
            <div>
              <label class="text-xs text-gray-500 block mb-1">IP 位址</label>
              <input
                v-model="addForm.ip"
                placeholder="例：10.79.1.100"
                class="w-full border border-gray-200 rounded-lg px-3 py-2 text-sm focus:outline-none focus:border-yellow-400"
              />
            </div>
            <div>
              <label class="text-xs text-gray-500 block mb-1">Token（32 位 hex）</label>
              <input
                v-model="addForm.token"
                placeholder="例：a1b2c3d4e5f6..."
                class="w-full border border-gray-200 rounded-lg px-3 py-2 text-sm font-mono focus:outline-none focus:border-yellow-400"
              />
            </div>
          </div>
          <div class="flex gap-2 mt-5">
            <button
              @click="showAddModal = false"
              class="flex-1 py-2 text-sm text-gray-500 border border-gray-200 rounded-lg hover:bg-gray-50"
            >
              取消
            </button>
            <button
              @click="handleAdd"
              :disabled="!addForm.name || !addForm.ip || !addForm.token"
              class="flex-1 py-2 text-sm bg-yellow-400 text-white rounded-lg hover:bg-yellow-500 disabled:opacity-50"
            >
              新增
            </button>
          </div>
        </div>
      </div>
    </Teleport>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useDevicesStore } from '@/stores/devices'
import LightCard from '@/components/LightCard.vue'
import FanCard from '@/components/FanCard.vue'

const store = useDevicesStore()
const devices = computed(() => store.devices)

const showAddModal = ref(false)
const addForm = ref({ name: '', ip: '', token: '', type: 'light' as 'light' | 'fan' })

onMounted(() => store.startPolling())
onUnmounted(() => store.stopPolling())

async function handleAdd() {
  if (!addForm.value.name || !addForm.value.ip || !addForm.value.token) return
  await store.addDevice(addForm.value.name, addForm.value.ip, addForm.value.token, addForm.value.type)
  addForm.value = { name: '', ip: '', token: '', type: 'light' }
  showAddModal.value = false
}
</script>
