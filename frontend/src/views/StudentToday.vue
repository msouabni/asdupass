<script setup>
import { computed, onMounted, ref } from "vue";
import { useRouter } from "vue-router";
import { api } from "../api.js";
import { logout } from "../composables/useAuth.js";

const router = useRouter();
const students = ref([]);
const studentId = ref(null);
const sessions = ref([]);
const expanded = ref(null);
const moodEmoji = ref("");
const moodNote = ref("");
const submitting = ref(false);
const error = ref(null);

async function load() {
  students.value = await api.students();
  if (students.value.length) studentId.value = students.value[0].id;
  await refresh();
}

async function refresh() {
  if (!studentId.value) return;
  try {
    sessions.value = await api.todaySessions(studentId.value);
  } catch (e) {
    error.value = e.message;
  }
}

async function logSession(session, completion, productive, difficulty = null) {
  submitting.value = true;
  try {
    await api.logSession(session.id, {
      completion,
      productive,
      perceived_difficulty: difficulty,
      note: moodEmoji.value ? `${moodEmoji.value} ${moodNote.value}`.trim() : null,
    });
    moodEmoji.value = "";
    moodNote.value = "";
    expanded.value = null;
    await refresh();
  } catch (e) {
    error.value = e.message;
  } finally {
    submitting.value = false;
  }
}

function doLogout() {
  logout();
  router.push({ name: "login" });
}

function formatHour(iso) {
  return iso.slice(11, 16);
}

const completed = computed(() =>
  sessions.value.filter((s) => s.completion !== null && s.completion >= 0.5).length,
);

const today = new Date().toLocaleDateString("fr-FR", {
  weekday: "long",
  day: "numeric",
  month: "long",
});

const KIND_LABEL = {
  first_pass: "découverte",
  review: "révision",
  consolidation: "consolidation",
  mock_exam: "concours blanc",
};

onMounted(load);
</script>

<template>
  <div class="min-h-screen flex flex-col max-w-md mx-auto px-5">
    <header class="pt-8 pb-6">
      <div class="flex items-baseline justify-between mb-3">
        <span class="text-xs uppercase tracking-[0.3em] text-bone">aujourd'hui</span>
        <button @click="doLogout" class="text-xs text-bone">déco</button>
      </div>
      <h1 class="text-3xl capitalize leading-tight">{{ today }}</h1>
      <p class="font-display italic text-ink-700 mt-2">
        <span v-if="sessions.length === 0">Aucune session — repos ou imprévu.</span>
        <span v-else>{{ completed }}/{{ sessions.length }} sessions complétées</span>
      </p>
    </header>

    <p v-if="error" class="text-ember-600 text-sm mb-4">{{ error }}</p>

    <main class="flex-1 space-y-3 pb-10">
      <article
        v-for="(s, idx) in sessions"
        :key="s.id"
        class="card overflow-hidden"
        :class="{
          'border-l-4 border-l-ember-500':
            s.kind === 'first_pass' && (s.completion === null || s.completion < 0.5),
          'border-l-4 border-l-sage-500': s.completion !== null && s.completion >= 0.5,
          'opacity-70': s.completion !== null && s.completion < 0.5,
        }"
      >
        <header
          class="px-4 py-3 flex items-center gap-3 cursor-pointer"
          @click="expanded === idx ? (expanded = null) : (expanded = idx)"
        >
          <span class="num text-ink-900 text-lg">{{ formatHour(s.planned_for) }}</span>
          <span class="text-xs tracking-wider uppercase text-bone">
            {{ KIND_LABEL[s.kind] || s.kind }}
          </span>
          <span v-if="s.completion !== null" class="ml-auto text-sage-600 text-sm">
            ✓ {{ Math.round(s.completion * 100) }}%
          </span>
          <span v-else class="ml-auto text-bone text-sm num">{{ s.duration_minutes }}'</span>
        </header>
        <div class="px-4 pb-3 text-sm text-ink-800">
          {{ (s.course_ids || []).join(" · ") }}
        </div>

        <Transition>
          <div v-if="expanded === idx && s.completion === null" class="border-t border-paper-200">
            <div class="p-4 grid grid-cols-3 gap-2">
              <button
                @click="logSession(s, 1.0, true, 3)"
                class="btn-ember text-sm"
                :disabled="submitting"
              >
                fait ✓
              </button>
              <button
                @click="logSession(s, 0.5, true, 3)"
                class="btn-outline text-sm"
                :disabled="submitting"
              >
                partiel
              </button>
              <button
                @click="logSession(s, 0.0, false, null)"
                class="btn-ghost text-sm"
                :disabled="submitting"
              >
                raté
              </button>
            </div>
            <div class="px-4 pb-4">
              <label class="label">Humeur (optionnel)</label>
              <div class="flex gap-2 mb-2">
                <button
                  v-for="e in ['😀', '🙂', '😐', '😟', '😩']"
                  :key="e"
                  type="button"
                  @click="moodEmoji = e"
                  class="text-2xl"
                  :class="moodEmoji === e ? '' : 'opacity-40'"
                >
                  {{ e }}
                </button>
              </div>
              <input
                v-model="moodNote"
                placeholder="Une phrase libre (optionnel)"
                class="input text-sm"
              />
            </div>
          </div>
        </Transition>

        <div v-if="s.completion !== null && s.note" class="px-4 py-2 text-xs text-bone italic">
          {{ s.note }}
        </div>
      </article>

      <div v-if="!sessions.length" class="card p-6 text-center text-bone">
        Rien pour aujourd'hui. Va prendre l'air.
      </div>
    </main>

    <footer class="text-center text-xs text-bone pb-6">
      asdu<span class="italic text-ember-500">pass</span> · friction cible &lt; 30 s/jour
    </footer>
  </div>
</template>

<style scoped>
.v-enter-active,
.v-leave-active {
  transition: max-height 0.18s ease;
  overflow: hidden;
}
.v-enter-from,
.v-leave-to {
  max-height: 0;
}
.v-enter-to,
.v-leave-from {
  max-height: 600px;
}
</style>
