<!--
  RegisterView.vue — Registration Page
  Allows new students and companies to create accounts.
  The form fields change based on which role is selected.
-->

<template>
  <div class="min-vh-100 d-flex align-items-center justify-content-center py-5" style="background: #0f0f1a;">

    <div class="card p-4 shadow-lg" style="width: 100%; max-width: 500px; border: 1px solid #2d2d4e;">

      <div class="text-center mb-4">
        <h2 class="fw-bold" style="color: #6c63ff;">🎓 PlaceMe</h2>
        <p class="text-secondary mb-0">Create your account</p>
      </div>

      <div v-if="error"   class="alert alert-danger py-2">{{ error }}</div>
      <div v-if="success" class="alert alert-success py-2">{{ success }}</div>

      <form @submit.prevent="handleRegister">

        <!-- Role Selection -->
        <div class="mb-3">
          <label class="form-label text-secondary">I am a...</label>
          <div class="d-flex gap-3">
            <div
              class="flex-fill text-center p-2 rounded border cursor-pointer"
              :class="form.role === 'student' ? 'border-primary bg-primary bg-opacity-25' : 'border-secondary'"
              style="cursor: pointer;"
              @click="form.role = 'student'"
            >
              👨‍🎓 Student
            </div>
            <div
              class="flex-fill text-center p-2 rounded border"
              :class="form.role === 'company' ? 'border-primary bg-primary bg-opacity-25' : 'border-secondary'"
              style="cursor: pointer;"
              @click="form.role = 'company'"
            >
              🏢 Company
            </div>
          </div>
        </div>

        <!-- Common fields for both roles -->
        <div class="mb-3">
          <label class="form-label text-secondary">Username</label>
          <input v-model="form.username" type="text" class="form-control bg-dark text-light border-secondary"
                 placeholder="johndoe" required />
        </div>

        <div class="mb-3">
          <label class="form-label text-secondary">Email</label>
          <input v-model="form.email" type="email" class="form-control bg-dark text-light border-secondary"
                 placeholder="you@example.com" required />
        </div>

        <div class="mb-3">
          <label class="form-label text-secondary">Password</label>
          <input v-model="form.password" type="password" class="form-control bg-dark text-light border-secondary"
                 placeholder="At least 6 characters" required />
        </div>

        <!-- Student-only fields (shown when role = 'student') -->
        <template v-if="form.role === 'student'">
          <div class="row g-3 mb-3">
            <div class="col">
              <label class="form-label text-secondary">Full Name</label>
              <input v-model="form.full_name" type="text" class="form-control bg-dark text-light border-secondary"
                     placeholder="John Doe" />
            </div>
            <div class="col">
              <label class="form-label text-secondary">Department</label>
              <select v-model="form.department" class="form-select bg-dark text-light border-secondary">
                <option value="">Select...</option>
                <option>CS</option>
                <option>IT</option>
                <option>EC</option>
                <option>ME</option>
                <option>CE</option>
                <option>EE</option>
              </select>
            </div>
          </div>
          <div class="row g-3 mb-3">
            <div class="col">
              <label class="form-label text-secondary">CGPA</label>
              <input v-model="form.cgpa" type="number" step="0.1" min="0" max="10"
                     class="form-control bg-dark text-light border-secondary" placeholder="8.5" />
            </div>
            <div class="col">
              <label class="form-label text-secondary">Graduation Year</label>
              <input v-model="form.graduation_year" type="number" min="2020" max="2030"
                     class="form-control bg-dark text-light border-secondary" placeholder="2025" />
            </div>
          </div>
          <div class="mb-3">
            <label class="form-label text-secondary">Phone</label>
            <input v-model="form.phone" type="text" class="form-control bg-dark text-light border-secondary"
                   placeholder="9876543210" />
          </div>
        </template>

        <!-- Company-only fields (shown when role = 'company') -->
        <template v-if="form.role === 'company'">
          <div class="mb-3">
            <label class="form-label text-secondary">Company Name</label>
            <input v-model="form.company_name" type="text" class="form-control bg-dark text-light border-secondary"
                   placeholder="Acme Corp" required />
          </div>
          <div class="mb-3">
            <label class="form-label text-secondary">HR Contact Email</label>
            <input v-model="form.hr_contact" type="email" class="form-control bg-dark text-light border-secondary"
                   placeholder="hr@acmecorp.com" />
          </div>
          <div class="mb-3">
            <label class="form-label text-secondary">Website</label>
            <input v-model="form.website" type="url" class="form-control bg-dark text-light border-secondary"
                   placeholder="https://acmecorp.com" />
          </div>
          <div class="mb-3">
            <label class="form-label text-secondary">Description</label>
            <textarea v-model="form.description" class="form-control bg-dark text-light border-secondary" rows="3"
                      placeholder="Brief company description..."></textarea>
          </div>
          <div class="alert alert-info py-2" style="font-size: 0.85rem;">
            ℹ️ Company registrations require admin approval before you can login.
          </div>
        </template>

        <button type="submit" class="btn w-100 fw-semibold" style="background: #6c63ff; color: white;"
                :disabled="loading || !form.role">
          <span v-if="loading" class="spinner-border spinner-border-sm me-2"></span>
          {{ loading ? 'Registering...' : 'Register' }}
        </button>

      </form>

      <p class="text-center text-secondary mt-3 mb-0">
        Already have an account?
        <router-link to="/" style="color: #6c63ff;">Sign in</router-link>
      </p>

    </div>
  </div>
</template>


<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import api from '../api.js'

const router = useRouter()

// All form fields in one reactive object
const form = ref({
  role: 'student',   // default to student
  username: '',
  email: '',
  password: '',
  // Student fields
  full_name: '',
  department: '',
  cgpa: '',
  graduation_year: '',
  phone: '',
  // Company fields
  company_name: '',
  hr_contact: '',
  website: '',
  description: '',
})

const loading = ref(false)
const error   = ref('')
const success = ref('')

async function handleRegister() {
  error.value   = ''
  success.value = ''
  loading.value = true

  try {
    const result = await api.register(form.value)
    success.value = result.message + ' Redirecting to login...'
    // Go back to login page after 2 seconds
    setTimeout(() => router.push('/'), 2000)
  } catch (err) {
    error.value = err.response?.data?.error || 'Registration failed.'
  } finally {
    loading.value = false
  }
}
</script>
