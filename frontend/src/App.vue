<!--
  App.vue — Root Component
  The top-level shell of the application.
  <router-view> renders whichever page the current URL points to.
-->

<template>
  <!-- Show a spinner while we check localStorage for a saved session -->
  <div v-if="store.loading" class="d-flex justify-content-center align-items-center vh-100">
    <div class="spinner-border text-primary" role="status">
      <span class="visually-hidden">Loading...</span>
    </div>
  </div>

  <!-- Once loaded, render the current route's component -->
  <router-view v-else />
</template>

<script setup>
import { onMounted } from 'vue'
import { store, restoreSession } from './store.js'

// On app startup: restore any saved login session from localStorage
onMounted(() => {
  restoreSession()
})
</script>

<style>
/* Global styles applied to the whole app */
body {
  background-color: #0f0f1a;
  color: #e0e0e0;
  font-family: 'Segoe UI', system-ui, -apple-system, sans-serif;
}

/* Custom dark theme for Bootstrap cards */
.card {
  background-color: #1a1a2e !important;
  border-color: #2d2d4e !important;
  color: #e0e0e0 !important;
}

/* Custom badge colours */
.badge-pending    { background-color: #f39c12; }
.badge-approved   { background-color: #27ae60; }
.badge-rejected   { background-color: #e74c3c; }
.badge-closed     { background-color: #7f8c8d; }
.badge-selected   { background-color: #27ae60; }
.badge-shortlisted { background-color: #3498db; }
.badge-applied    { background-color: #6c63ff; }
.badge-waiting    { background-color: #f39c12; }
</style>
