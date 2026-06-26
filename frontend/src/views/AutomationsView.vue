<template>
  <div class="min-h-screen bg-gray-50 p-6">
    <div class="max-w-4xl mx-auto">
      <!-- 標題列 -->
      <div class="flex items-center justify-between mb-8">
        <div>
          <h1 class="text-2xl font-bold text-gray-800">自動化規則</h1>
          <p class="text-sm text-gray-400 mt-1">{{ store.rules.length }} 條規則</p>
        </div>
        <button
          @click="openAddModal"
          class="px-4 py-2 text-sm bg-indigo-500 text-white rounded-lg hover:bg-indigo-600 transition-colors"
        >
          + 新增規則
        </button>
      </div>

      <!-- 錯誤訊息 -->
      <div v-if="store.error" class="mb-6 p-4 bg-red-50 border border-red-200 rounded-lg text-red-600 text-sm">
        {{ store.error }}
      </div>

      <!-- 載入中 -->
      <div v-if="store.loading && store.rules.length === 0" class="flex justify-center py-20">
        <div class="w-8 h-8 border-4 border-indigo-400 border-t-transparent rounded-full animate-spin" />
      </div>

      <!-- 規則清單 -->
      <div v-else-if="store.rules.length > 0" class="space-y-3">
        <div
          v-for="rule in store.rules"
          :key="rule.id"
          class="bg-white rounded-2xl p-5 shadow-sm border border-gray-100"
          :class="{ 'opacity-50': !rule.enabled }"
        >
          <div class="flex items-start justify-between">
            <div class="flex-1 min-w-0">
              <div class="flex items-center gap-2 mb-1">
                <span class="font-semibold text-gray-800">{{ rule.name }}</span>
                <span
                  class="text-xs px-2 py-0.5 rounded-full"
                  :class="rule.enabled ? 'bg-green-100 text-green-700' : 'bg-gray-100 text-gray-500'"
                >
                  {{ rule.enabled ? '啟用' : '停用' }}
                </span>
              </div>
              <p class="text-sm text-gray-500">
                <span class="font-mono bg-gray-100 px-1.5 py-0.5 rounded text-xs">{{ rule.sensor_type }}/{{ rule.sensor_id }}</span>
                <span class="mx-2 text-gray-300">→</span>
                <span>{{ describeAction(rule) }}</span>
              </p>
              <p class="text-xs text-gray-400 mt-1">
                觸發：值 {{ conditionLabel(rule.trigger.condition) }} {{ rule.trigger.value }}
                ｜冷卻 {{ rule.cooldown_seconds }}s
              </p>
            </div>
            <div class="flex items-center gap-2 ml-4 shrink-0">
              <button
                @click="store.toggleRule(rule.id)"
                class="p-1.5 rounded-lg text-gray-400 hover:text-indigo-500 hover:bg-indigo-50 transition-colors"
                :title="rule.enabled ? '停用' : '啟用'"
              >
                <svg v-if="rule.enabled" xmlns="http://www.w3.org/2000/svg" class="w-5 h-5" viewBox="0 0 24 24" fill="currentColor">
                  <path d="M17 7H7c-2.76 0-5 2.24-5 5s2.24 5 5 5h10c2.76 0 5-2.24 5-5s-2.24-5-5-5zm0 8c-1.66 0-3-1.34-3-3s1.34-3 3-3 3 1.34 3 3-1.34 3-3 3z"/>
                </svg>
                <svg v-else xmlns="http://www.w3.org/2000/svg" class="w-5 h-5" viewBox="0 0 24 24" fill="currentColor">
                  <path d="M17 7H7c-2.76 0-5 2.24-5 5s2.24 5 5 5h10c2.76 0 5-2.24 5-5s-2.24-5-5-5zm-10 8c-1.66 0-3-1.34-3-3s1.34-3 3-3 3 1.34 3 3-1.34 3-3 3z"/>
                </svg>
              </button>
              <button
                @click="store.deleteRule(rule.id)"
                class="p-1.5 rounded-lg text-gray-400 hover:text-red-500 hover:bg-red-50 transition-colors"
              >
                <svg xmlns="http://www.w3.org/2000/svg" class="w-5 h-5" viewBox="0 0 24 24" fill="currentColor">
                  <path d="M6 19c0 1.1.9 2 2 2h8c1.1 0 2-.9 2-2V7H6v12zM19 4h-3.5l-1-1h-5l-1 1H5v2h14V4z"/>
                </svg>
              </button>
            </div>
          </div>
        </div>
      </div>

      <!-- 空狀態 -->
      <div v-else class="text-center py-20 text-gray-400">
        <svg xmlns="http://www.w3.org/2000/svg" class="w-16 h-16 mx-auto mb-4 opacity-30" viewBox="0 0 24 24" fill="currentColor">
          <path d="M19 3H5c-1.1 0-2 .9-2 2v14c0 1.1.9 2 2 2h14c1.1 0 2-.9 2-2V5c0-1.1-.9-2-2-2zm-7 3c1.93 0 3.5 1.57 3.5 3.5S13.93 13 12 13s-3.5-1.57-3.5-3.5S10.07 6 12 6zm7 13H5v-.23c0-.62.28-1.2.76-1.58C7.47 15.82 9.64 15 12 15s4.53.82 6.24 2.19c.48.38.76.97.76 1.58V19z"/>
        </svg>
        <p class="text-lg font-medium">尚無規則</p>
        <p class="text-sm mt-1">點選「新增規則」開始設定自動化</p>
      </div>
    </div>

    <!-- 新增規則 Modal -->
    <Teleport to="body">
      <div
        v-if="showModal"
        class="fixed inset-0 bg-black/40 flex items-center justify-center z-50 p-4"
        @click.self="showModal = false"
      >
        <div class="bg-white rounded-2xl p-6 w-full max-w-md shadow-xl max-h-[90vh] overflow-y-auto">
          <h2 class="text-lg font-semibold text-gray-800 mb-4">新增自動化規則</h2>
          <div class="space-y-4">
            <!-- 規則名稱 -->
            <div>
              <label class="text-xs text-gray-500 block mb-1">規則名稱</label>
              <input
                v-model="form.name"
                placeholder="例：聲音偵測開燈"
                class="w-full border border-gray-200 rounded-lg px-3 py-2 text-sm focus:outline-none focus:border-indigo-400"
              />
            </div>

            <!-- 感測器 -->
            <div>
              <label class="text-xs text-gray-500 block mb-1">感測器</label>
              <div v-if="store.sensors.length > 0" class="mb-2">
                <select
                  class="w-full border border-gray-200 rounded-lg px-3 py-2 text-sm focus:outline-none focus:border-indigo-400"
                  @change="(e) => fillSensorFromSelect((e.target as HTMLSelectElement).value)"
                >
                  <option value="">— 選擇已知感測器 —</option>
                  <option v-for="s in store.sensors" :key="`${s.sensor_type}/${s.sensor_id}`" :value="`${s.sensor_type}/${s.sensor_id}`">
                    {{ s.sensor_type }}/{{ s.sensor_id }}（最新值：{{ s.last_value }}）
                  </option>
                </select>
              </div>
              <div class="flex gap-2">
                <div class="flex-1">
                  <input
                    v-model="form.sensor_type"
                    placeholder="類型（如 sound）"
                    class="w-full border border-gray-200 rounded-lg px-3 py-2 text-sm focus:outline-none focus:border-indigo-400"
                  />
                </div>
                <div class="flex-1">
                  <input
                    v-model="form.sensor_id"
                    placeholder="ID（如 living_room）"
                    class="w-full border border-gray-200 rounded-lg px-3 py-2 text-sm focus:outline-none focus:border-indigo-400"
                  />
                </div>
              </div>
            </div>

            <!-- 觸發條件 -->
            <div>
              <label class="text-xs text-gray-500 block mb-1">觸發條件</label>
              <div class="flex gap-2">
                <select
                  v-model="form.trigger_condition"
                  class="border border-gray-200 rounded-lg px-3 py-2 text-sm focus:outline-none focus:border-indigo-400"
                >
                  <option value="eq">= 等於</option>
                  <option value="gt">&gt; 大於</option>
                  <option value="lt">&lt; 小於</option>
                  <option value="gte">≥ 大於等於</option>
                  <option value="lte">≤ 小於等於</option>
                </select>
                <input
                  v-model.number="form.trigger_value"
                  type="number"
                  placeholder="值"
                  class="flex-1 border border-gray-200 rounded-lg px-3 py-2 text-sm focus:outline-none focus:border-indigo-400"
                />
              </div>
            </div>

            <!-- 目標設備 -->
            <div>
              <label class="text-xs text-gray-500 block mb-1">目標設備</label>
              <select
                v-model="form.device_id"
                class="w-full border border-gray-200 rounded-lg px-3 py-2 text-sm focus:outline-none focus:border-indigo-400"
              >
                <option value="">— 選擇設備 —</option>
                <option v-for="d in devicesStore.devices" :key="d.id" :value="d.id">
                  {{ d.name }}（{{ d.type }}）
                </option>
              </select>
            </div>

            <!-- 動作 -->
            <div v-if="form.device_id">
              <label class="text-xs text-gray-500 block mb-1">執行動作</label>
              <div class="space-y-2">
                <select
                  v-model="form.command"
                  class="w-full border border-gray-200 rounded-lg px-3 py-2 text-sm focus:outline-none focus:border-indigo-400"
                >
                  <option value="power">開關電源</option>
                  <option v-if="selectedDeviceType === 'light'" value="brightness">設定亮度</option>
                  <option v-if="selectedDeviceType === 'fan'" value="speed">設定風速</option>
                  <option v-if="selectedDeviceType === 'fan'" value="oscillate">設定擺頭</option>
                </select>
                <!-- power 動作 -->
                <div v-if="form.command === 'power'" class="flex gap-2">
                  <button
                    @click="form.power_on = true"
                    class="flex-1 py-2 text-sm rounded-lg border transition-colors"
                    :class="form.power_on ? 'bg-green-500 text-white border-green-500' : 'border-gray-200 text-gray-500'"
                  >開啟</button>
                  <button
                    @click="form.power_on = false"
                    class="flex-1 py-2 text-sm rounded-lg border transition-colors"
                    :class="!form.power_on ? 'bg-red-400 text-white border-red-400' : 'border-gray-200 text-gray-500'"
                  >關閉</button>
                </div>
                <!-- brightness -->
                <div v-if="form.command === 'brightness'">
                  <input
                    v-model.number="form.brightness"
                    type="range" min="1" max="100"
                    class="w-full accent-yellow-400"
                  />
                  <p class="text-xs text-center text-gray-500 mt-1">{{ form.brightness }}%</p>
                </div>
                <!-- speed -->
                <div v-if="form.command === 'speed'" class="flex gap-2">
                  <button
                    v-for="s in [1,2,3,4]" :key="s"
                    @click="form.speed = s"
                    class="flex-1 py-2 text-sm rounded-lg border transition-colors"
                    :class="form.speed === s ? 'bg-blue-400 text-white border-blue-400' : 'border-gray-200 text-gray-500'"
                  >{{ s }}</button>
                </div>
                <!-- oscillate -->
                <div v-if="form.command === 'oscillate'" class="flex gap-2">
                  <button
                    @click="form.oscillate_on = true"
                    class="flex-1 py-2 text-sm rounded-lg border transition-colors"
                    :class="form.oscillate_on ? 'bg-blue-400 text-white border-blue-400' : 'border-gray-200 text-gray-500'"
                  >開啟擺頭</button>
                  <button
                    @click="form.oscillate_on = false"
                    class="flex-1 py-2 text-sm rounded-lg border transition-colors"
                    :class="!form.oscillate_on ? 'bg-gray-400 text-white border-gray-400' : 'border-gray-200 text-gray-500'"
                  >關閉擺頭</button>
                </div>
              </div>
            </div>

            <!-- Cooldown -->
            <div>
              <label class="text-xs text-gray-500 block mb-1">冷卻時間（秒）</label>
              <input
                v-model.number="form.cooldown_seconds"
                type="number" min="0"
                class="w-full border border-gray-200 rounded-lg px-3 py-2 text-sm focus:outline-none focus:border-indigo-400"
              />
            </div>
          </div>

          <div class="flex gap-2 mt-5">
            <button
              @click="showModal = false"
              class="flex-1 py-2 text-sm text-gray-500 border border-gray-200 rounded-lg hover:bg-gray-50"
            >
              取消
            </button>
            <button
              @click="handleCreate"
              :disabled="!isFormValid"
              class="flex-1 py-2 text-sm bg-indigo-500 text-white rounded-lg hover:bg-indigo-600 disabled:opacity-50"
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
import { ref, computed, onMounted, watch } from 'vue'
import { useAutomationsStore } from '@/stores/automations'
import { useDevicesStore } from '@/stores/devices'
import type { AutomationRule } from '@/api/automations'

const store = useAutomationsStore()
const devicesStore = useDevicesStore()

onMounted(async () => {
  await Promise.all([store.fetchAll(), devicesStore.fetchAll()])
})

const showModal = ref(false)
const form = ref(defaultForm())

function defaultForm() {
  return {
    name: '',
    sensor_type: '',
    sensor_id: '',
    trigger_condition: 'eq' as 'eq' | 'gt' | 'lt' | 'gte' | 'lte',
    trigger_value: 1,
    device_id: '',
    command: 'power' as 'power' | 'brightness' | 'speed' | 'oscillate',
    power_on: true,
    brightness: 80,
    speed: 2,
    oscillate_on: true,
    cooldown_seconds: 30,
  }
}

function openAddModal() {
  form.value = defaultForm()
  showModal.value = true
}

const selectedDeviceType = computed(() => {
  const d = devicesStore.devices.find((d) => d.id === form.value.device_id)
  return d?.type ?? 'light'
})

// 設備類型支援的指令；切換設備後若目前指令不相容則退回 power，
// 避免建立例如「對燈泡設定風速」這種永遠不會生效的規則。
const commandsByType: Record<'light' | 'fan', Array<typeof form.value.command>> = {
  light: ['power', 'brightness'],
  fan: ['power', 'speed', 'oscillate'],
}

watch(selectedDeviceType, (type) => {
  if (!commandsByType[type].includes(form.value.command)) {
    form.value.command = 'power'
  }
})

const isFormValid = computed(() =>
  form.value.name.trim() !== '' &&
  form.value.sensor_type.trim() !== '' &&
  form.value.sensor_id.trim() !== '' &&
  form.value.device_id !== ''
)

function fillSensorFromSelect(value: string) {
  if (!value) return
  const [type, id] = value.split('/')
  form.value.sensor_type = type ?? ''
  form.value.sensor_id = id ?? ''
}

function buildActionParams() {
  const c = form.value.command
  if (c === 'power') return { on: form.value.power_on }
  if (c === 'brightness') return { value: form.value.brightness }
  if (c === 'speed') return { value: form.value.speed }
  if (c === 'oscillate') return { on: form.value.oscillate_on }
  return {}
}

async function handleCreate() {
  if (!isFormValid.value) return
  await store.createRule({
    name: form.value.name,
    sensor_id: form.value.sensor_id,
    sensor_type: form.value.sensor_type,
    trigger: { condition: form.value.trigger_condition, value: form.value.trigger_value },
    action: { device_id: form.value.device_id, command: form.value.command, params: buildActionParams() },
    cooldown_seconds: form.value.cooldown_seconds,
  })
  showModal.value = false
}

function conditionLabel(c: string) {
  const map: Record<string, string> = { eq: '=', gt: '>', lt: '<', gte: '≥', lte: '≤' }
  return map[c] ?? c
}

function describeAction(rule: AutomationRule) {
  const d = devicesStore.devices.find((d) => d.id === rule.action.device_id)
  const name = d?.name ?? '未知設備'
  const c = rule.action.command
  const p = rule.action.params
  if (c === 'power') return `${name}：${p.on ? '開啟' : '關閉'}`
  if (c === 'brightness') return `${name}：亮度 ${p.value}%`
  if (c === 'speed') return `${name}：風速 ${p.value}`
  if (c === 'oscillate') return `${name}：擺頭${p.on ? '開啟' : '關閉'}`
  return name
}
</script>
