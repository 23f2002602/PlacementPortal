<!--
  EditProfile.vue — Student profile editor
  Also handles resume upload.
-->

<template>
  <div style="min-height: 100vh; background: #0f0f1a;">

    <nav class="navbar navbar-dark px-4 py-3" style="background: #1a1a2e; border-bottom: 1px solid #2d2d4e;">
      <span class="navbar-brand fw-bold" style="color: #6c63ff;">🎓 PlaceMe</span>
      <router-link to="/student" class="btn btn-sm btn-outline-secondary">← Back to Dashboard</router-link>
    </nav>

    <div class="container py-4" style="max-width: 600px;">

      <h4 class="text-white mb-4">Edit Profile</h4>

      <div v-if="error"      class="alert alert-danger">{{ error }}</div>
      <div v-if="successMsg" class="alert alert-success">{{ successMsg }}</div>

      <!-- Profile loading spinner -->
      <div v-if="loading" class="text-center py-5">
        <div class="spinner-border text-primary"></div>
      </div>

      <div v-else>
        <!-- Profile form -->
        <div class="card p-4 mb-4">
          <h6 class="text-white mb-3">Personal Information</h6>
          <form @submit.prevent="saveProfile">

            <div class="mb-3">
              <label class="form-label text-secondary">Full Name</label>
              <input v-model="form.full_name" type="text" class="form-control bg-dark text-light border-secondary" />
            </div>

            <div class="row g-3 mb-3">
              <div class="col">
                <label class="form-label text-secondary">Department</label>
                <select v-model="form.department" class="form-select bg-dark text-light border-secondary">
                  <option value="">Select...</option>
                  <option>CS</option><option>IT</option><option>EC</option>
                  <option>ME</option><option>CE</option><option>EE</option>
                </select>
              </div>
              <div class="col">
                <label class="form-label text-secondary">CGPA (0–10)</label>
                <input v-model="form.cgpa" type="number" step="0.1" min="0" max="10"
                       class="form-control bg-dark text-light border-secondary" />
              </div>
            </div>

            <div class="row g-3 mb-3">
              <div class="col">
                <label class="form-label text-secondary">Graduation Year</label>
                <input v-model="form.graduation_year" type="number" min="2020" max="2030"
                       class="form-control bg-dark text-light border-secondary" />
              </div>
              <div class="col">
                <label class="form-label text-secondary">Phone</label>
                <input v-model="form.phone" type="text"
                       class="form-control bg-dark text-light border-secondary" />
              </div>
            </div>

            <button type="submit" class="btn btn-primary" :disabled="saving">
              <span v-if="saving" class="spinner-border spinner-border-sm me-1"></span>
              Save Profile
            </button>

          </form>
        </div>

        <!-- Resume upload section -->
        <div class="card p-4">
          <h6 class="text-white mb-3">Resume Upload</h6>

          <div v-if="currentResume" class="alert alert-info py-2 mb-3">
            📄 Current: <strong>{{ currentResume }}</strong>
          </div>

          <p class="text-secondary small mb-3">
            Allowed formats: PDF, DOC, DOCX. Max size: 5 MB.
          </p>

          <input type="file" ref="fileInput" accept=".pdf,.doc,.docx"
                 class="form-control bg-dark text-light border-secondary mb-3"
                 @change="onFileSelected" />

          <button class="btn btn-outline-primary" @click="uploadResume" :disabled="!selectedFile || uploading">
            <span v-if="uploading" class="spinner-border spinner-border-sm me-1"></span>
            Upload Resume
          </button>
        </div>
      </div>
    </div>
  </div>
</template>


<script setup>
import { ref, onMounted } from 'vue'
import api from '../api.js'

// State
const loading      = ref(true)
const saving       = ref(false)
const uploading    = ref(false)
const error        = ref('')
const successMsg   = ref('')
const currentResume = ref('')
const selectedFile = ref(null)

// Form data
const form = ref({
  full_name: '',
  department: '',
  cgpa: '',
  graduation_year: '',
  phone: '',
})

// Load current profile on mount
onMounted(async () => {
  try {
    const profile     = await api.getStudentProfile()
    form.value        = { ...profile }
    currentResume.value = profile.resume_path || ''
  } catch (e) {
    error.value = 'Failed to load profile.'
  } finally {
    loading.value = false
  }
})

// Save profile changes
async function saveProfile() {
  saving.value = true
  error.value  = ''
  successMsg.value = ''
  try {
    await api.updateStudentProfile(form.value)
    successMsg.value = 'Profile saved successfully!'
    setTimeout(() => { successMsg.value = '' }, 3000)
  } catch (e) {
    error.value = e.response?.data?.error || 'Failed to save profile.'
  } finally {
    saving.value = false
  }
}

// File selection handler
function onFileSelected(event) {
  selectedFile.value = event.target.files[0] || null
}

// Upload the selected resume file
async function uploadResume() {
  if (!selectedFile.value) return
  uploading.value = true
  error.value     = ''
  successMsg.value = ''
  try {
    // FormData is needed to send a file via HTTP
    const formData = new FormData()
    formData.append('resume', selectedFile.value)
    const result = await api.uploadResume(formData)
    currentResume.value = result.filename
    successMsg.value = 'Resume uploaded successfully!'
    selectedFile.value = null
  } catch (e) {
    error.value = e.response?.data?.error || 'Upload failed.'
  } finally {
    uploading.value = false
  }
}
</script>
