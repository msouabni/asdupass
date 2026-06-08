<script setup>
import { onMounted, ref, computed } from "vue";
import { api } from "../api.js";

const subjects = ref([]);
const courses = ref([]);
const status = ref(null);
const fileRef = ref(null);
const error = ref(null);

async function load() {
  subjects.value = await api.subjects();
  courses.value = await api.courses();
}

const groupedCourses = computed(() => {
  const map = new Map();
  for (const s of subjects.value) map.set(s.id, { subject: s, courses: [] });
  for (const c of courses.value) {
    if (!map.has(c.subject_id)) map.set(c.subject_id, { subject: { id: c.subject_id, name: c.subject_id }, courses: [] });
    map.get(c.subject_id).courses.push(c);
  }
  return [...map.values()].sort((a, b) => a.subject.name.localeCompare(b.subject.name));
});

async function onCsv(event) {
  const file = event.target.files?.[0];
  if (!file) return;
  error.value = null;
  status.value = "Import en cours…";
  try {
    const r = await api.ingestCsv(file);
    status.value = `✓ ${r.subjects_added} matière(s), ${r.courses_added} cours ajoutés${
      r.errors.length ? ` (${r.errors.length} erreurs)` : ""
    }`;
    await load();
  } catch (e) {
    error.value = e.message;
    status.value = null;
  }
}

async function reseed() {
  await api.seed();
  await load();
}

function daysSince(iso) {
  const d = new Date(iso);
  return Math.floor((Date.now() - d.getTime()) / 86400000);
}

onMounted(load);
</script>

<template>
  <div class="max-w-6xl mx-auto px-6 py-10 space-y-8">
    <header>
      <h1>Cours &amp; matières</h1>
      <p class="font-display italic text-ink-700">
        Le socle de données. Ingéré depuis l'Excel parent ou édité ici.
      </p>
    </header>

    <section class="card p-6">
      <h2 class="mb-3">Ingestion CSV</h2>
      <p class="text-sm text-ink-700 mb-4">
        Schéma attendu : <code class="font-mono text-xs">subject_id, subject_name, ue_coefficient, course_id, course_title, introduction_date, weight, difficulty</code>
      </p>
      <div class="flex items-center gap-3">
        <input
          type="file"
          accept=".csv"
          @change="onCsv"
          ref="fileRef"
          class="text-sm file:btn-outline file:mr-3 file:text-xs"
        />
        <button @click="reseed" class="btn-ghost text-xs">re-seed démo</button>
      </div>
      <p v-if="status" class="mt-3 text-sm text-sage-600">{{ status }}</p>
      <p v-if="error" class="mt-3 text-sm text-ember-600">{{ error }}</p>
    </section>

    <section class="space-y-6">
      <div v-for="g in groupedCourses" :key="g.subject.id" class="card overflow-hidden">
        <header class="px-5 py-3 bg-paper-200 border-b border-paper-300 flex items-baseline gap-3">
          <h3 class="!text-base">{{ g.subject.name }}</h3>
          <span class="tag">coeff {{ g.subject.ue_coefficient || "—" }}</span>
          <span class="text-xs text-bone num ml-auto">{{ g.courses.length }} cours</span>
        </header>
        <ul class="divide-y divide-paper-200">
          <li
            v-for="c in g.courses"
            :key="c.id"
            class="px-5 py-2 flex items-center gap-4 text-sm"
          >
            <span class="num text-bone w-24 text-xs">{{ c.introduction_date }}</span>
            <span class="text-ink-800 flex-1 truncate">{{ c.title }}</span>
            <span class="text-xs text-bone num">J-{{ daysSince(c.introduction_date) }}</span>
            <span class="tag" v-if="c.difficulty >= 4">⚙ {{ c.difficulty }}/5</span>
          </li>
        </ul>
      </div>
    </section>
  </div>
</template>
