import { ref } from 'vue'
import { toast } from './state'
interface Prompt extends Event { prompt(): Promise<void> }
export const installable = ref(false), standalone = ref(matchMedia('(display-mode: standalone),(display-mode: fullscreen)').matches)
let ask: Prompt | null = null
export function install() { void ask?.prompt(); ask = null; installable.value = false }
/** New versions wait until the user accepts: nobody loses a take because of an update */
export function startPwa() {
  addEventListener('beforeinstallprompt', e => { e.preventDefault(); ask = e as Prompt; installable.value = true })
  addEventListener('appinstalled', () => { installable.value = false })
  if (!import.meta.env.PROD || !('serviceWorker' in navigator)) return
  void import('virtual:pwa-register').then(({ registerSW }) => { const update = registerSW({ onNeedRefresh: () => toast('Hay una versión nueva', 'Actualizar', () => void update(true)) }) }).catch(() => {})
}
