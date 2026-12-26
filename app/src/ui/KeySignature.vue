<script setup lang="ts">
import { computed } from 'vue';
import { altered } from '../core/filter';
import { plural, t, tone } from '../core/i18n';
/** The staff with the sharps or flats of a key, for whoever does not know them by heart. `fifths`: sharps, or flats if negative */
const p = defineProps<{ fifths: number }>();
const n = computed(() => Math.abs(p.fifths));
/** The line or space of each one, counted downwards from the top line */
const ROWS = { sharp: [0, 3, -1, 2, 5, 1, 4], flat: [4, 1, 5, 2, 6, 3, 7] };
const marks = computed(() => ROWS[p.fifths > 0 ? 'sharp' : 'flat'].slice(0, n.value));
const wide = computed(() => 940 + n.value * 178);
const says = computed(() =>
  n.value
    ? plural(n.value, p.fifths > 0 ? 'sharp' : 'flat', p.fifths > 0 ? 'sharps' : 'flats')
    : t('No sharps or flats'),
);
// The drawings of the clef, the sharp and the flat are those of the scores: Leipzig, the font of Verovio (SIL OFL)
const CLEF =
  'M441 -245Q407 -251 365 -251Q278 -251 235 -231Q103 -168 48 -77Q7 -8 0 99Q0 102 -0.5 108.5Q-1 115 -1 118Q-1 200 44 288Q88 374 154 436Q227 504 307 563Q300 601 294 655Q289 709 289 744Q289 831 303.5 884Q318 937 358 1001Q410 1083 447 1083Q477 1083 516 991Q554 901 557 832L557 817Q557 740 542 690Q527 640 490 576Q436 493 392 458Q379 449 355 429L386 248Q402 250 414 250Q500 250 547 215Q636 150 645 31Q646 24 646 9Q646 -78 594 -142.5Q542 -207 465 -239Q469 -264 473 -292Q477 -320 482 -351.5Q487 -383 490 -401Q496 -438 496 -481Q496 -525 482 -551Q429 -648 324 -654Q322 -654 316 -654.5Q310 -655 308 -655Q257 -655 200 -628Q124 -592 120 -523L120 -512Q120 -468 140 -436Q166 -395 219 -392L225 -392Q261 -392 290 -418.5Q319 -445 322 -479L322 -488Q322 -564 217 -594Q242 -630 319 -630Q363 -630 401 -604.5Q439 -579 459 -545Q472 -522 472 -471Q472 -435 467 -404Q463 -378 454 -325Q445 -272 441 -245ZM461 939Q427 939 400 910.5Q373 882 357.5 837.5Q342 793 334 745Q326 697 326 653Q326 620 331 582Q404 639 458 710Q518 790 518 850L518 858Q512 939 463 939L461 939ZM406 119L460 -207Q570 -169 570 -46Q570 -31 569 -23Q559 119 418 119L406 119ZM382 117Q326 115 290 82.5Q254 50 254 -3L254 -10Q255 -43 279 -77.5Q303 -112 329 -125Q322 -129 319 -135Q206 -82 196 37L196 48Q196 95 221.5 137Q247 179 284 207Q318 232 362 243L333 413Q298 391 241 340Q168 276 132 221Q65 118 65 39L65 26Q73 -78 158 -150Q244 -223 361 -223Q398 -223 436 -214Q425 -148 404.5 -23Q384 102 382 117Z';
const SHARP =
  'M136 186L136 355L153 355L153 191L197 205L197 114L153 100L153 -65L197 -53L197 -144L153 -157L153 -312L136 -312L136 -162L60 -184L60 -339L43 -339L43 -190L0 -203L0 -113L43 -99L43 68L0 54L0 146L43 159L43 328L60 328L60 165L136 186ZM60 73L60 -94L136 -72L136 96L60 73Z';
const FLAT =
  'M20 110Q74 137 113 137Q142 137 167 124Q190 112 194 86L198 61Q198 22 153 -28Q104 -81 88 -96L0 -175L0 469L20 469L20 110ZM90 106Q54 106 20 77L20 -117Q63 -74 91 -33Q123 16 123 51Q123 56 123.5 63Q124 70 124 71Q124 89 113 101L105 104L90 106Z';
</script>
<template>
  <span class="ks">
    <svg :viewBox="`0 0 ${wide} 1500`" :style="{ aspectRatio: `${wide} / 1500` }" aria-hidden="true">
      <path v-for="k in 5" :key="k" class="line" :d="`M0 ${210 + k * 180}H${wide}`" />
      <path :d="CLEF" transform="translate(90 930) scale(.72 -.72)" />
      <path
        v-for="(row, k) in marks"
        :key="`${fifths}.${k}`"
        :d="fifths > 0 ? SHARP : FLAT"
        :transform="`translate(${735 + k * 178} ${390 + row * 90}) scale(.72 -.72)`"
      />
    </svg>
    <span class="says"
      ><b>{{ says }}</b
      ><span v-if="n">{{ altered(fifths).map(tone).join(' ') }}</span></span
    >
  </span>
</template>
<style scoped>
.ks {
  display: flex;
  align-items: center;
  gap: 14px;
}
svg {
  height: 80px;
  margin-left: -4px;
  fill: currentColor;
}
.line {
  stroke: currentColor;
  stroke-width: 15;
  opacity: 0.55;
}
.says {
  display: grid;
  font-size: 15px;
  line-height: 1.35;
  color: var(--dim);
}
.says b {
  font-weight: 600;
}
</style>
