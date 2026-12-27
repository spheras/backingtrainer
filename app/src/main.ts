import { able } from './core/older'; // the first: the rest already counts on it
import { createApp } from 'vue';
import '@fontsource-variable/gabarito';
import '@fontsource-variable/figtree';
import '@fontsource/caprasimo/latin.css'; // the letters of the old backgrounds: they are not fetched until one of them is worn
import '@fontsource/limelight/latin.css';
import '@fontsource/pixelify-sans/latin-600.css';
import '@fontsource/righteous/latin.css';
import './style.css';
import App from './App.vue';
import { boot, toast } from './core/state';
import { lasting } from './core/db';
import { startAwake } from './core/awake';
import { startNav } from './core/nav';
import { advise, startPwa } from './core/pwa';
import { curtain } from './core/splash';

for (const e of ['contextmenu', 'gesturestart'] as const)
  document.addEventListener(e, (x) => {
    if (!(x.target as HTMLElement).closest?.('input')) x.preventDefault();
  });
if (able()) {
  startPwa();
  startNav();
  boot()
    .then(() => {
      if (!lasting)
        toast('This browser does not allow data to be saved: your progress will be forgotten on closing');
    })
    .catch((e) => {
      console.error(e);
      toast('The browser does not allow data to be saved: your progress will not be remembered');
    })
    .finally(() => {
      advise();
      createApp(App).mount('#app');
      startAwake();
      document.getElementById('late')?.remove();
      curtain();
    });
}
// What index.html says to browsers that are too old, without waiting
else document.getElementById('late')!.style.visibility = 'visible';
