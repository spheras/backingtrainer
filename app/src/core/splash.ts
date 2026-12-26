/** Long enough to be seen and not to look like a blink; counted from the beginning, so whoever waited for the download waits no more */
const SEEN = 2200, // the picture is whole at 1.85 s
  FADE = 450;
/** Once is enough: on loading the page again it goes as soon as it can. Without storage, it is as if it were always the first time. */
function again(): boolean {
  try {
    const was = !!sessionStorage.getItem('splash');
    sessionStorage.setItem('splash', '1');
    return was;
  } catch {
    return false;
  }
}
/** Takes away the splash screen of index.html when there is something behind it. A touch or a key takes it away before. */
export function curtain() {
  const el = document.getElementById('splash'),
    app = document.getElementById('app')!;
  if (!el) return;
  const least = again() ? 0 : SEEN;
  let asked = false,
    gone = false;
  const ask = () => (asked = true);
  addEventListener('pointerdown', ask);
  addEventListener('keydown', ask);
  const look = () => {
    const now = performance.now();
    // Some screens come in a file of their own: an app with nothing in it yet is not worth seeing
    if (!gone && (app.firstElementChild || now > 15_000) && (asked || now >= least)) {
      gone = true;
      removeEventListener('pointerdown', ask);
      removeEventListener('keydown', ask);
      el.classList.add('gone');
      setTimeout(() => el.remove(), FADE);
    } else if (!gone) setTimeout(look, 50);
  };
  look();
}
