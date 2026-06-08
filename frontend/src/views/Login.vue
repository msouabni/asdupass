<script setup>
import { ref } from "vue";
import { useRouter } from "vue-router";
import { login } from "../composables/useAuth.js";
import { api } from "../api.js";

const router = useRouter();
const username = ref("parent");
const password = ref("change-me");
const error = ref(null);
const loading = ref(false);

async function submit() {
  error.value = null;
  loading.value = true;
  try {
    login(username.value, password.value);
    const me = await api.whoami();
    if (me.role === "parent") router.push({ name: "parent-dashboard" });
    else router.push({ name: "student-today" });
  } catch (e) {
    error.value = "Identifiants invalides";
  } finally {
    loading.value = false;
  }
}

function pickParent() {
  username.value = "parent";
  password.value = "change-me";
}

function pickStudent() {
  username.value = "student";
  password.value = "change-me";
}
</script>

<template>
  <main class="min-h-screen flex items-center justify-center px-6 py-10">
    <div class="max-w-md w-full">
      <header class="mb-10">
        <p class="text-xs tracking-[0.35em] uppercase text-bone mb-3">
          PASS · LAS · pilotage longitudinal
        </p>
        <h1 class="text-5xl md:text-6xl font-display font-medium leading-none text-ink-900">
          asdu<span class="italic text-ember-500">pass</span>
        </h1>
        <p class="mt-4 text-ink-700 font-display italic text-lg max-w-sm">
          Le tissu conjonctif entre la prépa, la fac, et la vie réelle.
        </p>
      </header>

      <form @submit.prevent="submit" class="card p-8 space-y-5">
        <div>
          <label class="label" for="u">Identifiant</label>
          <input id="u" v-model="username" class="input" autocomplete="username" />
        </div>
        <div>
          <label class="label" for="p">Mot de passe</label>
          <input
            id="p"
            v-model="password"
            type="password"
            class="input"
            autocomplete="current-password"
          />
        </div>

        <p v-if="error" class="text-sm text-ember-600">{{ error }}</p>

        <button type="submit" class="btn-ember w-full" :disabled="loading">
          {{ loading ? "…" : "Entrer" }}
        </button>

        <div class="divider !my-2" />

        <div class="flex gap-2 text-xs">
          <button type="button" class="btn-ghost flex-1" @click="pickParent">
            parent · démo
          </button>
          <button type="button" class="btn-ghost flex-1" @click="pickStudent">
            étudiant · démo
          </button>
        </div>
      </form>

      <footer class="mt-8 text-xs text-bone tracking-wide">
        V0 — N=1 longitudinal · runtime limité à 6 rule_types
      </footer>
    </div>
  </main>
</template>
