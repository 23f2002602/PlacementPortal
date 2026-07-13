<!--
  StudentDashboard.vue — Student's main page
  
  Tabs:
    Drives       → Browse approved drives and apply
    My Applications → Track application statuses
    History      → Full placement history + CSV export
-->

<template>
  <div style="min-height: 100vh; background: #0f0f1a;">

    <!-- Navbar -->
    <nav class="navbar navbar-dark px-4 py-3" style="background: #1a1a2e; border-bottom: 1px solid #2d2d4e;">
      <span class="navbar-brand fw-bold" style="color: #6c63ff;">🎓 PlaceMe</span>
      <div class="d-flex gap-2">
        <button class="btn btn-sm" :class="activeTab==='drives'?'btn-primary':'btn-outline-secondary'"
                @click="switchTab('drives')">Drives</button>
        <button class="btn btn-sm" :class="activeTab==='applications'?'btn-primary':'btn-outline-secondary'"
                @click="switchTab('applications')">My Applications</button>
        <button class="btn btn-sm" :class="activeTab==='history'?'btn-primary':'btn-outline-secondary'"
                @click="switchTab('history')">History</button>
        <router-link to="/profile" class="btn btn-sm btn-outline-secondary">Profile</router-link>
        <button class="btn btn-sm btn-outline-secondary" @click="logout">Logout</button>
      </div>
    </nav>

    <div class="container-fluid p-4">

      <!-- Student profile card (shown if profile is loaded) -->
      <div v-if="student" class="card p-3 mb-4 d-flex flex-row align-items-center gap-3">
        <div class="rounded-circle d-flex align-items-center justify-content-center fw-bold fs-4"
             style="width:50px;height:50px;background:#6c63ff;color:white;">
          {{ student.full_name?.[0] || student.username?.[0] || 'S' }}
        </div>
        <div>
          <div class="fw-bold text-white">{{ student.full_name || student.username }}</div>
          <div class="text-secondary small">
            {{ student.department || 'No dept' }}
            | CGPA: <strong class="text-white">{{ student.cgpa }}</strong>
            | Batch {{ student.graduation_year || '—' }}
          </div>
        </div>
      </div>

      <!-- Error message -->
      <div v-if="error" class="alert alert-danger">{{ error }}</div>
      <div v-if="successMsg" class="alert alert-success">{{ successMsg }}</div>

      <!-- Loading -->
      <div v-if="loading" class="text-center py-5">
        <div class="spinner-border text-primary"></div>
      </div>

      <!-- ── Drives Tab ── -->
      <div v-else-if="activeTab === 'drives'">
        <div class="d-flex justify-content-between align-items-center mb-3 flex-wrap gap-2">
          <h5 class="text-white mb-0">Placement Drives</h5>
          <div class="d-flex gap-2">
            <input v-model="driveSearch" type="text" class="form-control bg-dark text-light border-secondary"
                   placeholder="Search drives..." style="width:200px;" @input="filterDrives" />
            <div class="form-check form-switch d-flex align-items-center gap-2 ms-2">
              <input class="form-check-input" type="checkbox" id="eligibleOnly" v-model="eligibleOnly" @change="filterDrives" />
              <label class="form-check-label text-secondary" for="eligibleOnly">Eligible only</label>
            </div>
          </div>
        </div>

        <div v-if="filteredDrives.length === 0" class="text-center py-5 text-secondary">
          <div class="fs-1">💼</div>
          <p>No placement drives available right now.</p>
        </div>

        <div class="row g-3">
          <div class="col-md-6 col-lg-4" v-for="drive in filteredDrives" :key="drive.id">
            <div class="card h-100 p-3" :style="drive.eligible ? '' : 'opacity: 0.7;'">

              <div class="d-flex justify-content-between align-items-start mb-2">
                <div>
                  <h6 class="text-white mb-0">{{ drive.drive_name }}</h6>
                  <small class="text-secondary">{{ drive.company_name }}</small>
                </div>
                <span class="badge bg-secondary">{{ drive.interview_type }}</span>
              </div>

              <p class="text-secondary small mb-1">🧑‍💼 {{ drive.job_title }}</p>
              <p v-if="drive.salary" class="text-secondary small mb-1">💰 {{ drive.salary }}</p>
              <p v-if="drive.location" class="text-secondary small mb-2">📍 {{ drive.location }}</p>

              <!-- Deadline -->
              <p v-if="drive.application_deadline" class="small mb-2"
                 :class="isDeadlineSoon(drive.application_deadline) ? 'text-warning' : 'text-secondary'">
                ⏰ Deadline: {{ formatDate(drive.application_deadline) }}
              </p>

              <!-- Eligibility errors -->
              <div v-if="!drive.eligible && drive.eligibility_errors.length" class="mb-2">
                <span v-for="err in drive.eligibility_errors" :key="err"
                      class="badge bg-danger me-1 d-block text-start mb-1" style="font-size:0.7rem; white-space:normal;">
                  ❌ {{ err }}
                </span>
              </div>

              <!-- Action button -->
              <div class="mt-auto pt-2">
                <span v-if="drive.already_applied" class="badge bg-success w-100 py-2">✅ Applied</span>
                <button v-else-if="drive.eligible" class="btn btn-primary btn-sm w-100"
                        @click="applyToDrive(drive.id)" :disabled="applying === drive.id">
                  <span v-if="applying === drive.id" class="spinner-border spinner-border-sm me-1"></span>
                  Apply Now
                </button>
                <button v-else class="btn btn-outline-secondary btn-sm w-100" disabled>
                  Not Eligible
                </button>
              </div>

            </div>
          </div>
        </div>
      </div>

      <!-- ── Applications Tab ── -->
      <div v-else-if="activeTab === 'applications'">
        <h5 class="text-white mb-3">My Applications</h5>
        <div v-if="applications.length === 0" class="text-center py-5 text-secondary">
          You haven't applied to any drives yet.
        </div>
        <div class="table-responsive" v-else>
          <table class="table table-dark table-hover align-middle">
            <thead><tr>
              <th>Company</th><th>Drive</th><th>Job Title</th><th>Status</th><th>Applied</th>
            </tr></thead>
            <tbody>
              <tr v-for="app in applications" :key="app.id">
                <td>{{ app.company_name }}</td>
                <td>{{ app.drive_name }}</td>
                <td class="text-secondary small">{{ app.job_title }}</td>
                <td><span class="badge" :class="`badge-${app.status}`">{{ app.status }}</span></td>
                <td class="text-secondary small">{{ new Date(app.applied_at).toLocaleDateString() }}</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>

      <!-- ── History Tab ── -->
      <div v-else-if="activeTab === 'history'">
        <div class="d-flex justify-content-between align-items-center mb-3">
          <h5 class="text-white mb-0">Placement History</h5>
          <button class="btn btn-sm btn-outline-primary" @click="exportCsv" :disabled="exporting">
            <span v-if="exporting" class="spinner-border spinner-border-sm me-1"></span>
            📥 Export CSV
          </button>
        </div>
        <div v-if="history.length === 0" class="text-center py-5 text-secondary">
          No placement history yet.
        </div>
        <div class="table-responsive" v-else>
          <table class="table table-dark table-hover align-middle">
            <thead><tr>
              <th>Company</th><th>Drive</th><th>Job Title</th><th>Status</th><th>Applied</th>
            </tr></thead>
            <tbody>
              <tr v-for="app in history" :key="app.id">
                <td>{{ app.company_name }}</td>
                <td>{{ app.drive_name }}</td>
                <td class="text-secondary small">{{ app.job_title }}</td>
                <td><span class="badge" :class="`badge-${app.status}`">{{ app.status }}</span></td>
                <td class="text-secondary small">{{ new Date(app.applied_at).toLocaleDateString() }}</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>

    </div>
  </div>
</template>


<script setup>
import { ref, onMounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import api from '../api.js'
import { clearUser } from '../store.js'

const router = useRouter()

// State
const loading      = ref(true)
const student      = ref(null)
const drives       = ref([])
const applications = ref([])
const history      = ref([])
const activeTab    = ref('drives')
const driveSearch  = ref('')
const eligibleOnly = ref(false)
const applying     = ref(null)   // ID of drive currently being applied to
const exporting    = ref(false)
const error        = ref('')
const successMsg   = ref('')

// Load all dashboard data on component mount
onMounted(async () => {
  try {
    const data     = await api.getStudentDashboard()
    student.value  = data.student
    drives.value   = data.available_drives
    applications.value = data.my_applications
  } catch (e) {
    error.value = 'Failed to load dashboard.'
  } finally {
    loading.value = false
  }
})

// Filtered drives based on search and eligibility toggle
const filteredDrives = computed(() => {
  return drives.value.filter(d => {
    const matchesSearch = !driveSearch.value ||
      d.drive_name.toLowerCase().includes(driveSearch.value.toLowerCase()) ||
      d.job_title.toLowerCase().includes(driveSearch.value.toLowerCase())
    const matchesEligible = !eligibleOnly.value || d.eligible
    return matchesSearch && matchesEligible
  })
})

// Re-filter when search input changes (computed handles this automatically)
function filterDrives() { /* triggers re-computation */ }

// Switch tab and load data if needed
async function switchTab(tab) {
  activeTab.value = tab
  if (tab === 'history' && history.value.length === 0) {
    try {
      const data = await api.getHistory()
      history.value = data.history
    } catch (e) {
      error.value = 'Failed to load history.'
    }
  }
}

// Apply to a drive
async function applyToDrive(driveId) {
  applying.value = driveId
  error.value    = ''
  successMsg.value = ''
  try {
    await api.applyToDrive(driveId)
    // Refresh dashboard to update the applied status
    const data = await api.getStudentDashboard()
    drives.value   = data.available_drives
    applications.value = data.my_applications
    successMsg.value = 'Applied successfully!'
    setTimeout(() => { successMsg.value = '' }, 3000)
  } catch (e) {
    error.value = e.response?.data?.error || 'Failed to apply.'
  } finally {
    applying.value = null
  }
}

// Trigger CSV export
async function exportCsv() {
  exporting.value = true
  try {
    await api.exportCsv()
    successMsg.value = 'Export started! You will receive an email when it\'s ready.'
    setTimeout(() => { successMsg.value = '' }, 5000)
  } catch (e) {
    error.value = 'Export failed. Make sure Celery is running.'
  } finally {
    exporting.value = false
  }
}

// Format ISO date string to readable format
function formatDate(isoString) {
  return new Date(isoString).toLocaleDateString('en-IN', { day: 'numeric', month: 'short', year: 'numeric' })
}

// Check if deadline is within 3 days
function isDeadlineSoon(isoString) {
  const diff = new Date(isoString) - new Date()
  return diff > 0 && diff < 3 * 24 * 60 * 60 * 1000
}

function logout() {
  clearUser()
  router.push('/')
}
</script>
