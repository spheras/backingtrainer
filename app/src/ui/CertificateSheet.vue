<script setup lang="ts">
import { computed, onBeforeUnmount, ref, watch } from 'vue';
import { paint, type Certificate } from '../core/certificate';
import { figure, TOP, type Played } from '../core/audition';
import { honours, type Exam, type Grade } from '../core/exam';
import { PARTS, partId } from '../core/exam/course';
import { idOf, resultOf, subjects } from '../core/honours';
import { cardOf } from '../core/coach';
import { byline } from '../core/people';
import { t } from '../core/i18n';
import { saveFile } from '../core/save';
import { profile, saveProfile } from '../core/state';
import { HEAD } from '../core/teacher';
import { dress, look, teacher } from '../core/teachers';
import { courseTitle } from '../core/theory';
import head from '../assets/maestro/baton.webp';
import Icon from './Icon.vue';
import Sheet from './Sheet.vue';
/** The certificate of an exam or of a work, or the diploma of a whole grade: to look at, save, share or print. With one's name as one wants it. */
const p = defineProps<{
  of: { exam: Exam } | { grade: Grade } | { work: Played } | { /** of reading and theory */ course: Grade };
}>();
defineEmits<{ close: [] }>();
const name = ref(profile.value?.fullName || profile.value?.name || ''),
  url = ref(''),
  busy = ref(true);
let blob: Blob | null = null;
type Body = Omit<Certificate, 'name' | 'signs'>;
/** What is written on each kind */
function body(): Body {
  const x = p.of;
  if ('work' in x) {
    const { title, mark, rate, at } = x.work,
      c = cardOf(x.work.piece);
    return {
      title: t('Certificate'),
      says: [
        t('has played “{0}” from beginning to end', title),
        [
          c?.composer ? t(byline(c.composer)) : '',
          t('{0} out of 10', figure(mark)),
          t('at {0}% of its speed', Math.round(rate * 100)),
        ]
          .filter(Boolean)
          .join(' · '),
      ],
      figure: figure(mark),
      over: t('MARK'),
      at,
      honours: mark >= TOP,
    };
  }
  if ('exam' in x) {
    const { exam } = x,
      r = resultOf(exam.id)!;
    return {
      title: t('Certificate'),
      says: [
        exam.played
          ? t('has passed the playing exam of course {0}', exam.grade!)
          : t('has passed the exam of {0}', exam.subject ? t(exam.subject.name) : exam.title),
        [
          (!exam.subject || exam.subject.own) && teacher.value ? teacher.value.instrument.title : '',
          exam.grade && !exam.played ? t('Grade {0}', exam.grade) : '',
          exam.played
            ? t('{0} marks out of {1}', r.best, r.of)
            : t('{0} right answers out of {1}', r.best, r.of),
          honours(r) ? t('with honours') : '',
        ]
          .filter(Boolean)
          .join(' · '),
      ],
      figure: String(exam.grade ?? r.best),
      over: exam.grade ? t('GRADE') : t('MARK'),
      at: r.at!,
      honours: honours(r),
    };
  }
  if ('course' in x) {
    const l = PARTS.map((p) => resultOf(partId(x.course, p))!);
    return {
      title: t('Certificate'),
      says: [
        t('has passed the exam of course {0} of reading and theory', x.course),
        [t('Reading'), t('Rhythm'), t('Dictation'), t('Writing'), t('Theory')].join(' · '),
      ],
      figure: String(x.course),
      over: t('COURSE'),
      at: Math.max(...l.map((r) => r.at ?? 0)),
      honours: l.every((r) => r.best / r.of >= 0.95),
    };
  }
  const l = subjects.value.map((s) => resultOf(idOf(s, x.grade))!);
  return {
    title: t('Diploma'),
    says: [
      t('has passed all the exams of grade {0}', x.grade),
      subjects.value.map((s) => t(s.name)).join(' · '),
    ],
    figure: String(x.grade),
    over: t('GRADE'),
    at: Math.max(...l.map((r) => r.at ?? 0)),
    honours: l.every(honours),
  };
}
const what = computed<Certificate>(() => {
  const who = teacher.value;
  return {
    ...body(),
    name: name.value.trim() || '…',
    signs: [
      ...(who
        ? [{ picture: look(who.id, 'face'), name: who.name, is: t('Teacher of {0}', who.instrument.title) }]
        : []),
      { picture: head, name: HEAD, is: t('Head of the academy') },
    ],
  };
});
let wait = 0,
  turn = 0;
async function draw() {
  const mine = ++turn;
  busy.value = true;
  if (teacher.value) await dress(teacher.value.id);
  const v = await paint(what.value),
    b = await new Promise<Blob | null>((ok) => v.toBlob(ok, 'image/png'));
  if (mine !== turn || !b) return;
  blob = b;
  URL.revokeObjectURL(url.value);
  url.value = URL.createObjectURL(b);
  busy.value = false;
}
void draw();
watch(name, (n) => {
  clearTimeout(wait);
  wait = window.setTimeout(() => {
    void draw();
    if (profile.value) void saveProfile({ ...profile.value, fullName: n.trim() || undefined });
  }, 450);
});
onBeforeUnmount(() => {
  turn++;
  clearTimeout(wait);
  URL.revokeObjectURL(url.value);
});
const file = computed(() => {
  const x = p.of,
    is =
      'work' in x
        ? x.work.title
        : 'exam' in x
          ? x.exam.title
          : 'course' in x
            ? courseTitle(x.course)
            : `${what.value.title} ${x.grade}`;
  return `Tutti Academy - ${is} - ${what.value.name}.png`
    .replace(/[\\/:*?"<>|·]+/g, '')
    .replace(/ {2,}/g, ' ');
});
const save = () => blob && saveFile(file.value, blob, 'image/png');
function print() {
  const f = document.createElement('iframe');
  f.style.cssText = 'position:fixed;inset:auto 100% 100% auto;width:0;height:0;border:0';
  document.body.append(f);
  const d = f.contentDocument!,
    i = d.createElement('img'),
    s = d.createElement('style');
  s.textContent = '@page{size:A4 landscape;margin:0}body{margin:0}img{display:block;width:100vw}';
  d.head.append(s);
  i.onload = () => {
    f.contentWindow!.focus();
    f.contentWindow!.print();
    setTimeout(() => f.remove(), 60_000);
  };
  i.src = url.value;
  d.body.append(i);
}
</script>
<template>
  <Sheet :title="'grade' in of ? t('Your diploma') : t('Your certificate')" @close="$emit('close')">
    <div class="ce" :class="{ busy }"><img v-if="url" :src="url" :alt="what.says.join('. ')" /></div>
    <label class="nm"
      >{{ t('Name on it') }}<input v-model="name" type="text" maxlength="60" autocomplete="name"
    /></label>
    <div class="acts">
      <button class="btn main" :disabled="busy" @click="save">
        <Icon name="download" />{{ t('Save or share') }}</button
      ><button class="btn soft" :disabled="busy" @click="print">
        <Icon name="file" />{{ t('Print it') }}
      </button>
    </div>
  </Sheet>
</template>
<style scoped>
.ce {
  aspect-ratio: 2000/1414;
  border-radius: 12px;
  overflow: hidden;
  background: #fbf4e2;
}
.ce img {
  display: block;
  width: 100%;
  transition: opacity 0.2s;
}
.busy img {
  opacity: 0.6;
}
.nm {
  display: grid;
  gap: 6px;
  margin: 16px 0;
  font-weight: 600;
}
.acts {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
}
.acts .btn {
  flex: 1 1 180px;
}
</style>
