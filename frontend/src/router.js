import { createRouter, createWebHistory } from "vue-router";
import { auth } from "./composables/useAuth.js";

import Login from "./views/Login.vue";
import ParentLayout from "./views/ParentLayout.vue";
import ParentDashboard from "./views/ParentDashboard.vue";
import ParentCourses from "./views/ParentCourses.vue";
import ParentConstraints from "./views/ParentConstraints.vue";
import ParentEvents from "./views/ParentEvents.vue";
import StudentToday from "./views/StudentToday.vue";

const routes = [
  { path: "/", name: "login", component: Login },
  {
    path: "/parent",
    component: ParentLayout,
    meta: { requiresParent: true },
    children: [
      { path: "", name: "parent-dashboard", component: ParentDashboard },
      { path: "courses", name: "parent-courses", component: ParentCourses },
      { path: "constraints", name: "parent-constraints", component: ParentConstraints },
      { path: "events", name: "parent-events", component: ParentEvents },
    ],
  },
  { path: "/today", name: "student-today", component: StudentToday, meta: { requiresAuth: true } },
];

export const router = createRouter({
  history: createWebHistory(),
  routes,
});

router.beforeEach((to) => {
  if (to.meta.requiresParent && auth.value.role !== "parent") return { name: "login" };
  if (to.meta.requiresAuth && !auth.value.role) return { name: "login" };
});
