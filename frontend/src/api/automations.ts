import axios from 'axios'

export interface AutomationTrigger {
  condition: 'eq' | 'gt' | 'lt' | 'gte' | 'lte'
  value: number
}

export interface AutomationAction {
  device_id: string
  command: 'power' | 'brightness' | 'speed' | 'oscillate'
  params: Record<string, unknown>
}

export interface AutomationRule {
  id: string
  name: string
  enabled: boolean
  sensor_id: string
  sensor_type: string
  trigger: AutomationTrigger
  action: AutomationAction
  cooldown_seconds: number
}

export interface CreateAutomationRequest {
  name: string
  sensor_id: string
  sensor_type: string
  trigger: AutomationTrigger
  action: AutomationAction
  cooldown_seconds: number
}

export interface SensorInfo {
  sensor_id: string
  sensor_type: string
  last_value: number
  last_seen: string
}

const api = axios.create({ baseURL: '/api' })

export const automationsApi = {
  list: () => api.get<AutomationRule[]>('/automations').then((r) => r.data),

  create: (req: CreateAutomationRequest) =>
    api.post<AutomationRule>('/automations', req).then((r) => r.data),

  update: (id: string, req: CreateAutomationRequest) =>
    api.put<AutomationRule>(`/automations/${id}`, req).then((r) => r.data),

  remove: (id: string) => api.delete(`/automations/${id}`),

  toggle: (id: string) =>
    api.patch<AutomationRule>(`/automations/${id}/toggle`).then((r) => r.data),
}

export const sensorsApi = {
  list: () => api.get<SensorInfo[]>('/sensors').then((r) => r.data),
}
