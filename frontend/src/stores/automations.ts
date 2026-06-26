import { defineStore } from 'pinia'
import { ref } from 'vue'
import { automationsApi, sensorsApi, type AutomationRule, type CreateAutomationRequest, type SensorInfo } from '@/api/automations'

export const useAutomationsStore = defineStore('automations', () => {
  const rules = ref<AutomationRule[]>([])
  const sensors = ref<SensorInfo[]>([])
  const loading = ref(false)
  const error = ref<string | null>(null)

  async function fetchAll() {
    loading.value = true
    error.value = null
    try {
      ;[rules.value, sensors.value] = await Promise.all([
        automationsApi.list(),
        sensorsApi.list(),
      ])
    } catch {
      error.value = '無法載入自動化規則'
    } finally {
      loading.value = false
    }
  }

  async function createRule(req: CreateAutomationRequest) {
    const rule = await automationsApi.create(req)
    rules.value.push(rule)
  }

  async function updateRule(id: string, req: CreateAutomationRequest) {
    const updated = await automationsApi.update(id, req)
    const idx = rules.value.findIndex((r) => r.id === id)
    if (idx !== -1) rules.value[idx] = updated
  }

  async function deleteRule(id: string) {
    await automationsApi.remove(id)
    rules.value = rules.value.filter((r) => r.id !== id)
  }

  async function toggleRule(id: string) {
    const updated = await automationsApi.toggle(id)
    const idx = rules.value.findIndex((r) => r.id === id)
    if (idx !== -1) rules.value[idx] = updated
  }

  return {
    rules,
    sensors,
    loading,
    error,
    fetchAll,
    createRule,
    updateRule,
    deleteRule,
    toggleRule,
  }
})
