<script setup>
import { RouterLink, RouterView, useRouter } from "vue-router";
import { logout } from "../composables/useAuth.js";

const router = useRouter();
function doLogout() {
  logout();
  router.push({ name: "login" });
}
</script>

<template>
  <div class="min-h-screen flex flex-col">
    <header class="border-b border-paper-300 bg-paper-50">
      <div class="max-w-6xl mx-auto px-6 py-4 flex items-center gap-8">
        <div class="flex items-baseline gap-3">
          <span class="text-2xl font-display font-medium text-ink-900">
            asdu<span class="italic text-ember-500">pass</span>
          </span>
          <span class="tag">parent</span>
        </div>
        <nav class="flex-1 flex gap-6 text-sm">
          <RouterLink
            :to="{ name: 'parent-dashboard' }"
            class="text-ink-700 hover:text-ink-900"
            active-class="text-ember-500 font-medium"
            >Vue d'ensemble</RouterLink
          >
          <RouterLink
            :to="{ name: 'parent-courses' }"
            class="text-ink-700 hover:text-ink-900"
            active-class="text-ember-500 font-medium"
            >Cours & matières</RouterLink
          >
          <RouterLink
            :to="{ name: 'parent-events' }"
            class="text-ink-700 hover:text-ink-900"
            active-class="text-ember-500 font-medium"
            >Calendrier</RouterLink
          >
          <RouterLink
            :to="{ name: 'parent-constraints' }"
            class="text-ink-700 hover:text-ink-900"
            active-class="text-ember-500 font-medium"
            >Contraintes</RouterLink
          >
        </nav>
        <button @click="doLogout" class="text-sm text-bone hover:text-ink-800">déco</button>
      </div>
    </header>
    <main class="flex-1">
      <RouterView />
    </main>
    <footer class="border-t border-paper-300 py-4 text-center text-xs text-bone">
      asdupass · V0 · greedy solver · TODO M2 → CP-SAT
    </footer>
  </div>
</template>
