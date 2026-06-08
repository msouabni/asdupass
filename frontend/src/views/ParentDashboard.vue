<script setup>
import { computed, onMounted, ref } from "vue";
import { api } from "../api.js";

const students = ref([]);
const studentId = ref(null);
const dashboard = ref(null);
const sessions = ref([]);
const generating = ref(false);
const lastMeta = ref(null);
const error = ref(null);

async function load() {
  students.value = await api.students();
  if (students.value.length && !studentId.value) {
    studentId.value = students.value[0].id;
  }
  if (studentId.value) await refresh();
}

async function refresh() {
  try {
    dashboard.value = await api.dashboard(studentId.value, 4);
    sessions.value = await api.sessions(
      studentId.value,
      isoDateOffset(0),
      isoDateOffset(28),
    );
  } catch (e) {
    error.value = e.message;
  }
}

async function generate() {
  generating.value = true;
  error.value = null;
  try {
    const resp = await api.generatePlan({
      student_id: studentId.value,
      horizon_days: 28,
    });
    lastMeta.value = resp.solver_meta;
    await refresh();
  } catch (e) {
    error.value = e.message;
  } finally {
    generating.value = false;
  }
}

async function ensureSeed() {
  await api.seed();
  await load();
}

function isoDateOffset(days) {
  const d = new Date();
  d.setDate(d.getDate() + days);
  return d.toISOString().slice(0, 10);
}

const sessionsByDay = computed(() => {
  const map = new Map();
  for (const s of sessions.value) {
    const key = s.planned_for.slice(0, 10);
    if (!map.has(key)) map.set(key, []);
    map.get(key).push(s);
  }
  return [...map.entries()].sort();
});

function formatHour(iso) {
  return iso.slice(11, 16);
}

function dayLabel(iso) {
  const d = new Date(iso);
  return d.toLocaleDateString("fr-FR", { weekday: "short", day: "2-digit", month: "short" });
}

function minutesToHours(m) {
  return (m / 60).toFixed(1);
}

onMounted(load);
</script>

<template>
  <div class="max-w-6xl mx-auto px-6 py-10 space-y-10">
    <section v-if="!students.length" class="card p-8 text-center">
      <h2 class="mb-3">Base vide</h2>
      <p class="text-ink-700 mb-6">
        Aucun étudiant. Lance le seed pour peupler la base avec un jeu de démo cohérent.
      </p>
      <button @click="ensureSeed" class="btn-ember">Seeder la démo</button>
    </section>

    <template v-else>
      <header class="flex items-end justify-between gap-6 flex-wrap">
        <div>
          <p class="text-xs uppercase tracking-[0.3em] text-bone mb-2">
            étudiant suivi
          </p>
          <h1 class="text-4xl">
            {{ students.find((s) => s.id === studentId)?.name || "—" }}
          </h1>
          <p class="text-ink-700 font-display italic">
            {{ students.length }} profil(s) · {{ sessions.length }} sessions sur 28 jours
          </p>
        </div>
        <div class="flex gap-3">
          <button @click="refresh" class="btn-outline">Rafraîchir</button>
          <button @click="generate" class="btn-ember" :disabled="generating">
            {{ generating ? "Génération…" : "Générer un plan 28 jours" }}
          </button>
        </div>
      </header>

      <p v-if="error" class="text-ember-600">{{ error }}</p>

      <!-- METRICS -->
      <section v-if="dashboard" class="grid md:grid-cols-3 gap-4">
        <div class="card p-6">
          <p class="text-xs uppercase tracking-wider text-bone mb-2">
            Exécution globale (4 sem.)
          </p>
          <p class="num text-5xl text-ink-900">
            {{ Math.round((dashboard.overall_execution_rate || 0) * 100) }}%
          </p>
          <p class="text-xs text-bone mt-2">
            objectif &gt; 60% — proxy du pilotage longitudinal
          </p>
        </div>
        <div class="card p-6">
          <p class="text-xs uppercase tracking-wider text-bone mb-2">
            Charge planifiée 28j
          </p>
          <p class="num text-5xl text-ink-900">
            {{ minutesToHours(sessions.reduce((a, s) => a + s.duration_minutes, 0)) }}<span
              class="text-2xl text-bone"
              >h</span
            >
          </p>
          <p class="text-xs text-bone mt-2">
            {{ sessions.length }} sessions sur l'horizon courant
          </p>
        </div>
        <div class="card p-6">
          <p class="text-xs uppercase tracking-wider text-bone mb-2">Solveur</p>
          <p class="num text-2xl text-ink-900 mt-1">
            {{ lastMeta?.engine || "greedy_v0" }}
          </p>
          <p class="text-xs text-bone mt-2">
            <span v-if="lastMeta">
              {{ lastMeta.demands_initial }} demandes, {{ lastMeta.demands_remaining_unplaced }}
              non placées
            </span>
            <span v-else>aucune génération récente</span>
          </p>
        </div>
      </section>

      <!-- WEAK SIGNALS -->
      <section v-if="dashboard" class="card p-6">
        <h2 class="mb-4">Signaux faibles</h2>
        <ul class="space-y-2">
          <li
            v-for="(sig, i) in dashboard.weak_signals"
            :key="i"
            class="font-display italic text-ink-800"
          >
            {{ sig }}
          </li>
        </ul>
      </section>

      <!-- PLAN CALENDAR -->
      <section>
        <h2 class="mb-4">Plan généré</h2>
        <div v-if="!sessions.length" class="card p-8 text-bone">
          Aucune session planifiée. Lance la génération depuis l'en-tête.
        </div>
        <div v-else class="space-y-3">
          <div v-for="[day, items] in sessionsByDay" :key="day" class="card overflow-hidden">
            <div
              class="px-5 py-2 bg-paper-200 border-b border-paper-300 flex items-baseline gap-3"
            >
              <span class="font-display text-ink-900 capitalize">
                {{ dayLabel(day) }}
              </span>
              <span class="text-xs text-bone num">
                {{ items.reduce((a, s) => a + s.duration_minutes, 0) }} min
              </span>
            </div>
            <ul class="divide-y divide-paper-200">
              <li
                v-for="s in items"
                :key="s.id"
                class="px-5 py-3 flex items-center gap-5 text-sm"
              >
                <span class="num text-ink-900 w-14">{{ formatHour(s.planned_for) }}</span>
                <span
                  :class="
                    s.kind === 'first_pass'
                      ? 'tag-ember'
                      : s.kind === 'review'
                      ? 'tag-sage'
                      : 'tag'
                  "
                  >{{ s.kind }}</span
                >
                <span class="flex-1 text-ink-800 truncate">
                  {{ (s.course_ids || []).join(" · ") }}
                </span>
                <span class="num text-bone">{{ s.duration_minutes }}'</span>
              </li>
            </ul>
          </div>
        </div>
      </section>
    </template>
  </div>
</template>
