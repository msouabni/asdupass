<script setup>
import { computed, onMounted, ref } from "vue";
import { api } from "../api.js";

const events = ref([]);
const subjects = ref([]);
const form = ref({ subject_id: "", kind: "td", event_date: "", note: "" });
const error = ref(null);

async function load() {
  events.value = await api.events();
  subjects.value = await api.subjects();
  if (!form.value.subject_id && subjects.value[0]) form.value.subject_id = subjects.value[0].id;
}

async function submit() {
  error.value = null;
  try {
    await api.createEvent({ ...form.value });
    form.value.note = "";
    await load();
  } catch (e) {
    error.value = e.message;
  }
}

async function remove(id) {
  await api.deleteEvent(id);
  await load();
}

const sorted = computed(() =>
  [...events.value].sort((a, b) => a.event_date.localeCompare(b.event_date)),
);

const KIND_LABEL = { td: "TD", examen_blanc: "Examen blanc", examen_final: "Examen final" };

onMounted(load);
</script>

<template>
  <div class="max-w-5xl mx-auto px-6 py-10 space-y-8">
    <header>
      <h1>Calendrier</h1>
      <p class="font-display italic text-ink-700">
        TDs, examens blancs, examen final. Le solveur lit ces dates pour caler les buffers.
      </p>
    </header>

    <section class="card p-6">
      <h2 class="mb-4">Nouvel événement</h2>
      <form @submit.prevent="submit" class="grid md:grid-cols-4 gap-3 items-end">
        <div>
          <label class="label">Matière</label>
          <select v-model="form.subject_id" class="input">
            <option v-for="s in subjects" :key="s.id" :value="s.id">{{ s.name }}</option>
          </select>
        </div>
        <div>
          <label class="label">Type</label>
          <select v-model="form.kind" class="input">
            <option value="td">TD</option>
            <option value="examen_blanc">Examen blanc</option>
            <option value="examen_final">Examen final</option>
          </select>
        </div>
        <div>
          <label class="label">Date</label>
          <input v-model="form.event_date" type="date" class="input" required />
        </div>
        <button type="submit" class="btn-ember">Ajouter</button>
        <div class="md:col-span-4">
          <input v-model="form.note" class="input" placeholder="Note (optionnel)" />
        </div>
      </form>
      <p v-if="error" class="text-ember-600 mt-3">{{ error }}</p>
    </section>

    <section>
      <h2 class="mb-3">À venir</h2>
      <ul class="card divide-y divide-paper-200">
        <li v-if="!sorted.length" class="p-6 text-bone">Aucun événement.</li>
        <li v-for="e in sorted" :key="e.id" class="px-5 py-3 flex items-center gap-4 text-sm">
          <span class="num text-ink-900 w-28">{{ e.event_date }}</span>
          <span class="tag">{{ KIND_LABEL[e.kind] }}</span>
          <span class="flex-1 text-ink-800">{{ e.subject_id }}</span>
          <span class="text-bone italic font-display">{{ e.note }}</span>
          <button @click="remove(e.id)" class="text-xs text-ember-600 hover:text-ember-500">
            supprimer
          </button>
        </li>
      </ul>
    </section>
  </div>
</template>
