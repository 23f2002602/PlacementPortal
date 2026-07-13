// src/store.js — Global State Management (Simple, no Vuex)
//
// Instead of Vuex or Pinia, we use Vue's built-in `reactive()` to create
// a single shared object. Any component can import this and read/write it.
//
// Usage in any .vue file:
//   import { store, setUser, clearUser } from '../store.js'
//   console.log(store.user)  // read state
//   setUser(userData)        // update state

import { reactive } from 'vue'

// The global state object
export const store = reactive({
  // The logged-in user (null if not logged in)
  user: null,

  // Whether we're still checking if the user is logged in on page load
  loading: true,
})


// ── Helper functions to update state ──────────────────────────

/**
 * Call this after a successful login.
 * Saves the user object to state AND to localStorage (to survive page refreshes).
 */
export function setUser(userData) {
  store.user = userData
  localStorage.setItem('user', JSON.stringify(userData))
}

/**
 * Call this on logout.
 * Clears the user from both state and localStorage.
 */
export function clearUser() {
  store.user = null
  localStorage.removeItem('user')
  localStorage.removeItem('access_token')
  localStorage.removeItem('refresh_token')
}

/**
 * Call this on app startup to restore session from localStorage.
 * If the user was logged in before, they don't have to log in again.
 */
export function restoreSession() {
  const savedUser = localStorage.getItem('user')
  if (savedUser) {
    store.user = JSON.parse(savedUser)
  }
  store.loading = false
}
