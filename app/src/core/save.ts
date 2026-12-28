import { t } from './i18n';
import { toast } from './state';

/** Hands a file over: with the share panel on phones and tablets, and as a download on computers */
export async function saveFile(name: string, data: string | Blob, type: string) {
  const f = new File([data], name, { type });
  if (matchMedia('(pointer:coarse)').matches && (await shareFile(f))) return;
  download(name, f);
}
/** Whether files of this kind can be sent from here to another app */
export const shareable = (name: string, type: string) =>
  !!navigator.canShare?.({ files: [new File([''], name, { type })] });
/** The share panel of the system, to send a file to somebody. False if it could not be shown; closing it is an answer too. */
export async function shareFile(f: File): Promise<boolean> {
  if (!navigator.canShare?.({ files: [f] })) return false;
  try {
    await navigator.share({ files: [f] });
    return true;
  } catch (x) {
    return (x as Error).name === 'AbortError';
  }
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
