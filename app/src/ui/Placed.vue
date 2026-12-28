<script setup lang="ts">
import { computed, onMounted } from 'vue';
import { t } from '../core/i18n';
import { course, HEAD } from '../core/teacher';
import { teacher } from '../core/teachers';
import { chapters, openBook } from '../core/theory';
import Icon from './Icon.vue';
/** On enrolling: the course that comes of what one has said, of theory and of the instrument, with what is learned in it. One less, or one more, if
 *  it is not one's own. */
const theory = defineModel<number>('theory', { required: true }),
  level = defineModel<number>('level', { required: true });
onMounted(() => void openBook().catch(() => {}));
const near = (l: number[], n: number) => l.find((x) => x >= n) ?? l[l.length - 1];
const both = computed(() => {
  const units = [
    {
      key: 'theory',
      title: t('Theory'),
      who: HEAD,
      n: theory.value,
      all: chapters.value.map((u) => ({ n: u.grade as number, title: u.title })),
    },
    {
      key: 'level',
      title: teacher.value?.instrument.title ?? '',
      who: teacher.value?.name ?? '',
      n: level.value,
      all: course.value.map((u) => ({ n: u.level, title: u.title })),
    },
  ] as const;
  return units.flatMap((x) => {
    const l = [...new Set(x.all.map((u) => u.n))].sort((a, b) => a - b);
    if (!l.length || !x.n) return [];
    const n = near(l, x.n);
    return [
      {
        ...x,
        n,
        of: l.length,
        less: l[l.indexOf(n) - 1],
        more: l[l.indexOf(n) + 1],
        what: x.all.filter((u) => u.n === n).map((u) => u.title),
      },
    ];
  });
});
const to = (key: 'theory' | 'level', n: number) =>
  key === 'theory' ? (theory.value = n) : (level.value = n);
</script>
<template>
  <section v-for="x in both" :key="x.key" class="pl">
    <div class="tp">
      <h2>
        <small>{{ t('{0}, with {1}', x.title, x.who) }}</small>{{ t('Course {0} of {1}', x.n, x.of) }}
      </h2>
      <button
        class="btn round soft"
        :disabled="!x.less"
        :aria-label="t('{0}: one course less', x.title)"
        @click="to(x.key, x.less)"
      >
        <Icon name="minus" /></button
      ><button
        class="btn round soft"
        :disabled="!x.more"
        :aria-label="t('{0}: one course more', x.title)"
        @click="to(x.key, x.more)"
      >
        <Icon name="plus" />
      </button>
    </div>
    <p>{{ x.what.slice(0, 5).join(' · ') }}{{ x.what.length > 5 ? '…' : '' }}</p>
  </section>
</template>
<style scoped>
.pl {
  padding: 14px 16px;
  border-radius: var(--r);
  background: var(--card);
}
.tp {
  display: flex;
  align-items: center;
  gap: 8px;
}
h2 {
  flex: 1;
  min-width: 0;
  font-size: 22px;
}
small {
  display: block;
  color: var(--gold);
  font: 600 15px/1.3 var(--body);
  letter-spacing: 0;
}
p {
  margin-top: 8px;
  color: var(--dim);
  font-size: 15px;
}
</style>
