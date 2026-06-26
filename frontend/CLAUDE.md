# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Development Commands

```bash
npm run dev          # 開發伺服器 http://localhost:5173
npm run type-check   # TypeScript 型別檢查（vue-tsc）
npm run build        # type-check + vite build
```

無測試框架，以瀏覽器手動驗證。Node.js 需 `^20.19.0 || >=22.12.0`。

## 架構

### 資料流

```
views / components
    ↓ 呼叫 store action（樂觀更新 ref，失敗時 re-fetch）
stores (Pinia，composition style)
    ↓ 呼叫 api 函式
api/devices.ts / api/automations.ts（axios，baseURL: /api）
    ↓ Vite proxy 轉發
後端 http://localhost:8000
```

### Stores

- **`stores/devices.ts`** — 10 秒輪詢（`startPolling` / `stopPolling`），`HomeView` 在 `onMounted` / `onUnmounted` 控制輪詢生命週期。所有寫入指令先樂觀更新本地 ref，API 失敗則呼叫 `fetchAll()` 回滾。
- **`stores/automations.ts`** — 無輪詢，使用者操作才更新。`fetchAll()` 同時平行請求 `/api/automations` 與 `/api/sensors`。

### 元件設計

- `LightCard` / `FanCard` — 純展示元件，接收 `DeviceStatus` prop，透過 emit 把事件（`power` / `brightness` / `speed` / `oscillate` / `remove`）往上傳給 `HomeView`，由 view 呼叫 store action。元件本身持有 `localBrightness` / `localSpeed` ref 作為滑桿暫存，`watch` prop 變化時同步。
- `AutomationsView` — 所有邏輯內聯於 view，包含表單 `defaultForm()` / `buildActionParams()` / `isFormValid` computed。

### 新增設備類型

1. 新增 `src/components/XxxCard.vue`（參考 `LightCard` / `FanCard` 結構：接收 `DeviceStatus` prop，emit 事件）
2. 在 `HomeView.vue` 的 `v-for` 區塊加 `v-if="device.type === 'xxx'"` 分支
3. 在 `AutomationsView.vue` 的動作 `<select>` 加對應 `<option>`，並在 `buildActionParams()` 加分支

### Tailwind CSS v4

使用 `@tailwindcss/vite` plugin（非 PostCSS），設定直接寫在 `src/assets/base.css`，不需 `tailwind.config.js`。
