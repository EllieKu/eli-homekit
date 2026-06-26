import { defineStore } from 'pinia'
import { ref } from 'vue'
import { devicesApi, type DeviceStatus } from '@/api/devices'

export const useDevicesStore = defineStore('devices', () => {
  const devices = ref<DeviceStatus[]>([])
  const loading = ref(false)
  const error = ref<string | null>(null)

  let pollTimer: ReturnType<typeof setInterval> | null = null

  async function fetchAll() {
    loading.value = true
    error.value = null
    try {
      devices.value = await devicesApi.list()
    } catch {
      error.value = '無法連線到後端，請確認後端服務正在執行'
    } finally {
      loading.value = false
    }
  }

  function startPolling() {
    fetchAll()
    pollTimer = setInterval(fetchAll, 10_000)
  }

  function stopPolling() {
    if (pollTimer) clearInterval(pollTimer)
  }

  async function setPower(id: string, on: boolean) {
    const device = devices.value.find((d) => d.id === id)
    if (device) device.power = on ? 'on' : 'off'
    try {
      await devicesApi.setPower(id, on)
    } catch {
      await fetchAll()
    }
  }

  async function setBrightness(id: string, value: number) {
    const device = devices.value.find((d) => d.id === id)
    if (device) device.brightness = value
    try {
      await devicesApi.setBrightness(id, value)
    } catch {
      await fetchAll()
    }
  }

  async function setSpeed(id: string, value: number) {
    const device = devices.value.find((d) => d.id === id)
    if (device) device.speed = value
    try {
      await devicesApi.setSpeed(id, value)
    } catch {
      await fetchAll()
    }
  }

  async function setOscillate(id: string, on: boolean) {
    const device = devices.value.find((d) => d.id === id)
    if (device) device.oscillate = on
    try {
      await devicesApi.setOscillate(id, on)
    } catch {
      await fetchAll()
    }
  }

  async function addDevice(name: string, ip: string, token: string, type: 'light' | 'fan' = 'light') {
    await devicesApi.add(name, ip, token, type)
    await fetchAll()
  }

  async function removeDevice(id: string) {
    try {
      await devicesApi.remove(id)
      devices.value = devices.value.filter((d) => d.id !== id)
    } catch {
      error.value = '刪除設備失敗，請稍後再試'
      await fetchAll()
    }
  }

  return {
    devices,
    loading,
    error,
    fetchAll,
    startPolling,
    stopPolling,
    setPower,
    setBrightness,
    setSpeed,
    setOscillate,
    addDevice,
    removeDevice,
  }
})
