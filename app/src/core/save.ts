import { t } from './i18n';
import { toast } from './state';

/** Hands a file over: with the share panel on phones and tablets, and as a download on computers */
export async function saveFile(name: string, data: string | Blob, type: string) {
  const f = new File([data], name, { type });
  if (matchMedia('(pointer:coarse)').matches && navigator.canShare?.({ files: [f] })) {
    try {
      await navigator.share({ files: [f] });
      return;
    } catch (x) {
      if ((x as Error).name === 'AbortError') return;
    }
  }
  download(name, f);
}
export function download(name: string, data: string | Blob, type?: string) {
  const f = data instanceof File ? data : new File([data], name, { type });
  if (window.top !== window)
    return toast(t('Files cannot be saved from this test page. In the installed app they can.'));
  const a = document.createElement('a');
  a.href = URL.createObjectURL(f);
  a.download = name;
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 5000);
}
