// src/main.js — Application Entry Point
// This is the first JS file that runs. It creates the Vue app,
// attaches the router, and mounts it to the <div id="app"> in index.html.

import { createApp } from 'vue'
import App from './App.vue'
import router from './router/index.js'

// Create the Vue application
const app = createApp(App)

// Give it a router (handles page navigation without full reloads)
app.use(router)

// Mount the app — this replaces <div id="app"> with our Vue components
app.mount('#app')
