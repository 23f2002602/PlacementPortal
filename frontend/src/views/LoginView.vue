<!--
  LoginView.vue — Login Page
  
  This is a Vue Single File Component (SFC).
  Every SFC has 3 sections:
    <template> → the HTML markup
    <script setup> → the JavaScript logic (Composition API)
    <style scoped> → CSS that only applies to this component
-->

<template>
  <div class="min-vh-100 d-flex align-items-center justify-content-center" style="background: #0f0f1a;">

    <div class="card p-4 shadow-lg" style="width: 100%; max-width: 420px; border: 1px solid #2d2d4e;">

      <!-- Logo / Title -->
      <div class="text-center mb-4">
        <h2 class="fw-bold" style="color: #6c63ff;">🎓 PlaceMe</h2>
        <p class="text-secondary mb-0">College Placement Portal</p>
      </div>

      <!-- Error message (shows only if there's an error) -->
      <div v-if="error" class="alert alert-danger py-2" role="alert">
        {{ error }}
      </div>

      <!-- Login Form -->
      <form @submit.prevent="handleLogin">

        <div class="mb-3">
          <label for="email" class="form-label text-secondary">Email Address</label>
          <input
            id="email"
            v-model="form.email"
            type="email"
            class="form-control bg-dark text-light border-secondary"
            placeholder="you@example.com"
            required
          />
        </div>

        <div class="mb-4">
          <label for="password" class="form-label text-secondary">Password</label>
          <input
            id="password"
            v-model="form.password"
            type="password"
            class="form-control bg-dark text-light border-secondary"
            placeholder="••••••••"
            required
          />
        </div>

        <!-- Submit button — shows spinner while loading -->
        <button
          type="submit"
          class="btn w-100 fw-semibold"
          style="background: #6c63ff; color: white;"
          :disabled="loading"
        >
          <span v-if="loading" class="spinner-border spinner-border-sm me-2" role="status"></span>
          {{ loading ? 'Signing in...' : 'Sign In' }}
        </button>

      </form>

      <!-- Link to register page -->
      <p class="text-center text-secondary mt-3 mb-0">
        Don't have an account?
        <router-link to="/register" style="color: #6c63ff;">Register here</router-link>
      </p>

    </div>
  </div>
</template>


<script setup>
// Import Vue utilities and our custom modules
import { ref } from 'vue'            // ref() creates reactive variables
import { useRouter } from 'vue-router'
import api from '../api.js'
import { setUser } from '../store.js'

const router = useRouter()

// Reactive form data — these update automatically when the user types
const form = ref({
  email: '',
  password: ''
})

const loading = ref(false)  // true while the API request is in progress
const error   = ref('')     // error message to display

// Called when the form is submitted
async function handleLogin() {
  error.value   = ''        // clear previous error
  loading.value = true

  try {
    // Call the login API endpoint
    const data = await api.login(form.value)

    // Save tokens to localStorage (so they survive page refresh)
    localStorage.setItem('access_token', data.access_token)
    localStorage.setItem('refresh_token', data.refresh_token)

    // Save user info to global store
    setUser(data.user)

    // Navigate to the correct dashboard based on role
    router.push(`/${data.user.role}`)

  } catch (err) {
    // Show the error message from the server, or a generic one
    error.value = err.response?.data?.error || 'Login failed. Please try again.'
  } finally {
    loading.value = false
  }
}
</script>
