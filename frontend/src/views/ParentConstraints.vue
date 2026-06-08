<script setup>
import { computed, onMounted, ref } from "vue";
import { api } from "../api.js";

const constraints = ref([]);
const error = ref(null);

async function load() {
  constraints.value = await api.constraints();
}

const grouped = computed(() => {
  const map = new Map();
  for (const c of constraints.value) {
    if (!map.has(c.family)) map.set(c.family, []);
    map.get(c.family).push(c);
  }
  return [...map.entries()].sort();
});

async function toggle(c) {
  try {
    const updated = await api.toggleConstraint(c.id, !c.active);
    Object.assign(c, updated);
  } catch (e) {
    error.value = e.message;
  }
}

const FAMILY_LABEL = {
  temporal: "Temporelles",
  capacity: "Capacité",
  repetition: "Répétition espacée",
  relational: "Relationnelles",
  conditional: "Conditionnelles",
  preferential: "Préférentielles",
  personal: "Personnelles",
};

onMounted(load);
</script>

<template>
  <div class="max-w-5xl mx-auto px-6 py-10 space-y-8">
    <header>
      <h1>Contraintes</h1>
      <p class="font-display italic text-ink-700">
        Les règles qui pilotent le moteur de planification. Hard = obligatoires, Soft = pénalisées.
      </p>
      <p class="text-xs text-bone mt-2">
        V0 — runtime limité à 6 rule_types. Toute extension passe par l'agent architect.
      </p>
    </header>

    <p v-if="error" class="text-ember-600">{{ error }}</p>

    <section v-for="[family, items] in grouped" :key="family" class="space-y-3">
      <h2 class="!text-lg">{{ FAMILY_LABEL[family] || family }}</h2>
      <div class="grid md:grid-cols-2 gap-3">
        <article
          v-for="c in items"
          :key="c.id"
          class="card p-5"
          :class="!c.active && 'opacity-60'"
        >
          <div class="flex items-start justify-between gap-3 mb-2">
            <code class="font-mono text-xs text-ink-700">{{ c.id }}</code>
            <button
              @click="toggle(c)"
              class="text-xs"
              :class="c.active ? 'text-sage-600' : 'text-bone'"
            >
              {{ c.active ? "● active" : "○ inactive" }}
            </button>
          </div>
          <p class="text-ink-800 font-display italic mb-2">{{ c.rationale }}</p>
          <div class="flex gap-2 flex-wrap mt-3">
            <span :class="c.category === 'hard' ? 'tag-ember' : 'tag-sage'">{{ c.category }}</span>
            <span class="tag">{{ c.predicate.rule_type }}</span>
            <span v-if="c.scope?.weekdays" class="tag">
              {{ c.scope.weekdays.join(", ") }}
            </span>
            <span v-if="c.scope?.subjects" class="tag">
              {{ c.scope.subjects.length }} matière(s)
            </span>
          </div>
          <details class="mt-3 text-xs">
            <summary class="cursor-pointer text-bone">params</summary>
            <pre class="num bg-paper-200 p-2 mt-2 rounded-sm overflow-x-auto">{{
              JSON.stringify(c.predicate.rule_params, null, 2)
            }}</pre>
          </details>
        </article>
      </div>
    </section>
  </div>
</template>
