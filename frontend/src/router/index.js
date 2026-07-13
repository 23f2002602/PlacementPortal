// src/router/index.js — Vue Router Configuration
//
// Vue Router maps URL paths to components.
// When the user visits /login, LoginView.vue is rendered.
// Navigation guards check if the user is allowed to visit a route.

import { createRouter, createWebHistory } from 'vue-router'
import { store } from '../store.js'

// Lazy-load each page component (loads only when needed — faster initial load)
const LoginView        = () => import('../views/LoginView.vue')
const RegisterView     = () => import('../views/RegisterView.vue')
const AdminDashboard   = () => import('../views/AdminDashboard.vue')
const CompanyDashboard = () => import('../views/CompanyDashboard.vue')
const StudentDashboard = () => import('../views/StudentDashboard.vue')
const EditProfile      = () => import('../views/EditProfile.vue')

// Route definitions
const routes = [
  { path: '/',          component: LoginView },
  { path: '/register',  component: RegisterView },
  { path: '/admin',     component: AdminDashboard,   meta: { role: 'admin'   } },
  { path: '/company',   component: CompanyDashboard, meta: { role: 'company' } },
  { path: '/student',   component: StudentDashboard, meta: { role: 'student' } },
  { path: '/profile',   component: EditProfile,      meta: { requiresAuth: true } },
  // Catch-all: redirect unknown routes to home
  { path: '/:pathMatch(.*)*', redirect: '/' },
]

const router = createRouter({
  history: createWebHistory(),  // uses real URLs (no hash)
  routes
})


// ── Navigation Guard ───────────────────────────────────────────
// Runs before every route change.
// Prevents logged-out users from seeing protected pages,
// and prevents logged-in users from going to login/register again.
router.beforeEach((to, from, next) => {
  const user = store.user

  // If trying to visit login or register while already logged in
  if ((to.path === '/' || to.path === '/register') && user) {
    // Redirect to the user's dashboard
    return next(`/${user.role}`)
  }

  // If the route requires a specific role
  if (to.meta.role) {
    if (!user) {
      return next('/')          // not logged in → go to login
    }
    if (user.role !== to.meta.role) {
      return next(`/${user.role}`)  // wrong role → go to correct dashboard
    }
  }

  // If the route just needs any authenticated user
  if (to.meta.requiresAuth && !user) {
    return next('/')
  }

  next()  // all good — proceed
})

export default router
