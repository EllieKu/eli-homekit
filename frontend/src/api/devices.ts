import axios from 'axios'

export interface DeviceStatus {
  id: string
  name: string
  ip: string
  type: 'light' | 'fan'
  power: 'on' | 'off' | 'unknown'
  online: boolean
  // light
  brightness: number
  // fan
  speed: number
  oscillate: boolean
}

const api = axios.create({ baseURL: '/api' })

export const devicesApi = {
  list: () => api.get<DeviceStatus[]>('/devices').then((r) => r.data),

  status: (id: string) =>
    api.get<DeviceStatus>(`/devices/${id}/status`).then((r) => r.data),

  add: (name: string, ip: string, token: string, type: 'light' | 'fan' = 'light') =>
    api.post('/devices', { name, ip, token, type }).then((r) => r.data),

  remove: (id: string) => api.delete(`/devices/${id}`),

  setPower: (id: string, on: boolean) =>
    api.post(`/devices/${id}/power`, { on }).then((r) => r.data),

  setBrightness: (id: string, value: number) =>
    api.post(`/devices/${id}/brightness`, { value }).then((r) => r.data),

  setSpeed: (id: string, value: number) => // value 1-4
    api.post(`/devices/${id}/speed`, { value }).then((r) => r.data),

  setOscillate: (id: string, on: boolean) =>
    api.post(`/devices/${id}/oscillate`, { on }).then((r) => r.data),
}
