import { createApp } from 'vue';
import '@fontsource-variable/gabarito';
import '@fontsource-variable/figtree';
import './style.css';
import App from './App.vue';
import { boot, toast } from './core/state';
import { lasting } from './core/db';
import { startNav } from './core/nav';
import { startPwa } from './core/pwa';

for (const e of ['contextmenu', 'gesturestart'] as const)
  document.addEventListener(e, (x) => {
    if (!(x.target as HTMLElement).closest?.('input')) x.preventDefault();
  });
startPwa();
startNav();
boot()
  .then(() => {
    if (!lasting) toast('Este navegador no deja guardar datos: al cerrar se olvidará tu progreso');
  })
  .catch((e) => {
    console.error(e);
    toast('El navegador no deja guardar datos: no se recordará tu progreso');
  })
  .finally(() => createApp(App).mount('#app'));
