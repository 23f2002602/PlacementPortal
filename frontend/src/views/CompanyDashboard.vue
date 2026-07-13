<!--
  CompanyDashboard.vue — Company's main page
  
  Tabs:
    Overview      → Stats + status check
    My Drives     → All drives + create new drive
    Applicants    → View and manage applicants per drive
-->

<template>
  <div style="min-height: 100vh; background: #0f0f1a;">

    <!-- Navbar -->
    <nav class="navbar navbar-dark px-4 py-3" style="background: #1a1a2e; border-bottom: 1px solid #2d2d4e;">
      <span class="navbar-brand fw-bold" style="color: #6c63ff;">🎓 PlaceMe</span>
      <div class="d-flex gap-2">
        <button class="btn btn-sm" :class="activeTab==='overview'?'btn-primary':'btn-outline-secondary'"
                @click="switchTab('overview')">Overview</button>
        <button class="btn btn-sm" :class="activeTab==='drives'?'btn-primary':'btn-outline-secondary'"
                @click="switchTab('drives')">My Drives</button>
        <button class="btn btn-sm" :class="activeTab==='applicants'?'btn-primary':'btn-outline-secondary'"
                @click="switchTab('applicants')">Applicants</button>
        <button class="btn btn-sm btn-outline-secondary" @click="logout">Logout</button>
      </div>
    </nav>

    <div class="container-fluid p-4">

      <!-- Messages -->
      <div v-if="error"      class="alert alert-danger">{{ error }}</div>
      <div v-if="successMsg" class="alert alert-success">{{ successMsg }}</div>

      <!-- Loading -->
      <div v-if="loading" class="text-center py-5">
        <div class="spinner-border text-primary"></div>
      </div>

      <!-- ── Overview Tab ── -->
      <div v-else-if="activeTab === 'overview'">
        <div v-if="company" class="mb-4">
          <h4 class="text-white mb-1">{{ company.company_name }}</h4>
          <p class="text-secondary mb-2">{{ company.description || 'No description yet.' }}</p>
          <div v-if="company.approval_status === 'pending'" class="alert alert-warning">
            ⏳ Your company registration is pending admin approval. You can't post drives yet.
          </div>
          <div v-else-if="company.approval_status === 'rejected'" class="alert alert-danger">
            ❌ Your company registration was rejected. Contact the admin.
          </div>
          <div v-else class="alert alert-success">
            ✅ Company approved. You can post placement drives.
          </div>
        </div>

        <!-- Stats -->
        <div class="row g-3" v-if="dashData">
          <div class="col-md-4">
            <div class="card text-center p-4">
              <div class="fs-1">📋</div>
              <div class="fs-2 fw-bold" style="color:#6c63ff;">{{ dashData.total_drives }}</div>
              <div class="text-secondary small">Total Drives</div>
            </div>
          </div>
          <div class="col-md-4">
            <div class="card text-center p-4">
              <div class="fs-1">👥</div>
              <div class="fs-2 fw-bold" style="color:#6c63ff;">{{ dashData.total_applicants }}</div>
              <div class="text-secondary small">Total Applicants</div>
            </div>
          </div>
          <div class="col-md-4">
            <div class="card text-center p-4">
              <div class="fs-1">✅</div>
              <div class="fs-2 fw-bold" style="color:#6c63ff;">
                {{ dashData.drives?.filter(d => d.status === 'approved').length || 0 }}
              </div>
              <div class="text-secondary small">Active Drives</div>
            </div>
          </div>
        </div>
      </div>

      <!-- ── My Drives Tab ── -->
      <div v-else-if="activeTab === 'drives'">

        <!-- Create Drive button (only for approved companies) -->
        <div class="d-flex justify-content-between align-items-center mb-4">
          <h5 class="text-white mb-0">My Placement Drives</h5>
          <button v-if="company?.approval_status === 'approved'"
                  class="btn btn-primary btn-sm" @click="showCreateForm = !showCreateForm">
            {{ showCreateForm ? 'Cancel' : '+ New Drive' }}
          </button>
        </div>

        <!-- Create Drive Form -->
        <div v-if="showCreateForm" class="card p-4 mb-4">
          <h6 class="text-white mb-3">Create New Drive</h6>
          <form @submit.prevent="createDrive">
            <div class="row g-3 mb-3">
              <div class="col">
                <label class="form-label text-secondary">Drive Name</label>
                <input v-model="driveForm.drive_name" class="form-control bg-dark text-light border-secondary"
                       placeholder="Campus Hiring 2025" required />
              </div>
              <div class="col">
                <label class="form-label text-secondary">Job Title</label>
                <input v-model="driveForm.job_title" class="form-control bg-dark text-light border-secondary"
                       placeholder="Software Engineer" required />
              </div>
            </div>

            <div class="mb-3">
              <label class="form-label text-secondary">Job Description</label>
              <textarea v-model="driveForm.job_description" class="form-control bg-dark text-light border-secondary" rows="3"></textarea>
            </div>

            <div class="row g-3 mb-3">
              <div class="col">
                <label class="form-label text-secondary">Salary (e.g. ₹6 LPA)</label>
                <input v-model="driveForm.salary" class="form-control bg-dark text-light border-secondary" placeholder="₹6 LPA" />
              </div>
              <div class="col">
                <label class="form-label text-secondary">Location</label>
                <input v-model="driveForm.location" class="form-control bg-dark text-light border-secondary" placeholder="Bangalore" />
              </div>
              <div class="col">
                <label class="form-label text-secondary">Interview Type</label>
                <select v-model="driveForm.interview_type" class="form-select bg-dark text-light border-secondary">
                  <option>In-person</option>
                  <option>Online</option>
                  <option>Hybrid</option>
                </select>
              </div>
            </div>

            <!-- Eligibility Criteria -->
            <div class="row g-3 mb-3">
              <div class="col">
                <label class="form-label text-secondary">Min CGPA (0 = no min)</label>
                <input v-model="driveForm.min_cgpa" type="number" step="0.1" min="0" max="10"
                       class="form-control bg-dark text-light border-secondary" placeholder="7.0" />
              </div>
              <div class="col">
                <label class="form-label text-secondary">Application Deadline</label>
                <input v-model="driveForm.application_deadline" type="datetime-local"
                       class="form-control bg-dark text-light border-secondary" />
              </div>
            </div>

            <div class="mb-3">
              <label class="form-label text-secondary">Eligible Branches (comma-separated, blank = all)</label>
              <input v-model="branchesInput" class="form-control bg-dark text-light border-secondary"
                     placeholder="CS, IT, EC" />
            </div>

            <div class="mb-3">
              <label class="form-label text-secondary">Grad Years (comma-separated, blank = all)</label>
              <input v-model="gradYearsInput" class="form-control bg-dark text-light border-secondary"
                     placeholder="2025, 2026" />
            </div>

            <button type="submit" class="btn btn-primary" :disabled="creating">
              <span v-if="creating" class="spinner-border spinner-border-sm me-1"></span>
              Submit for Approval
            </button>
          </form>
        </div>

        <!-- Drives list -->
        <div class="row g-3">
          <div class="col-md-6" v-for="d in drives" :key="d.id">
            <div class="card p-3">
              <div class="d-flex justify-content-between align-items-start mb-2">
                <div>
                  <h6 class="text-white mb-0">{{ d.drive_name }}</h6>
                  <small class="text-secondary">{{ d.job_title }}</small>
                </div>
                <span class="badge" :class="`badge-${d.status}`">{{ d.status }}</span>
              </div>
              <p class="text-secondary small mb-1">👥 {{ d.applicant_count }} applicants</p>
              <p v-if="d.salary" class="text-secondary small mb-1">💰 {{ d.salary }}</p>
              <div class="d-flex gap-2 mt-2">
                <button class="btn btn-sm btn-outline-info" @click="viewApplicants(d)">
                  View Applicants
                </button>
                <button v-if="d.status === 'approved'" class="btn btn-sm btn-outline-danger"
                        @click="closeDrive(d.id)">Close</button>
              </div>
            </div>
          </div>
          <div v-if="drives.length === 0" class="col text-center py-4 text-secondary">
            No drives posted yet.
          </div>
        </div>
      </div>

      <!-- ── Applicants Tab ── -->
      <div v-else-if="activeTab === 'applicants'">
        <div v-if="!selectedDrive">
          <p class="text-secondary">Select a drive from "My Drives" to view applicants.</p>
          <!-- Quick drive select -->
          <div class="row g-3">
            <div class="col-md-4" v-for="d in drives.filter(d => d.applicant_count > 0)" :key="d.id">
              <div class="card p-3" style="cursor:pointer;" @click="viewApplicants(d)">
                <h6 class="text-white">{{ d.drive_name }}</h6>
                <p class="text-secondary small mb-0">{{ d.applicant_count }} applicant(s)</p>
              </div>
            </div>
          </div>
        </div>

        <div v-else>
          <div class="d-flex justify-content-between align-items-center mb-3">
            <h5 class="text-white">Applicants — {{ selectedDrive.drive_name }}</h5>
            <button class="btn btn-sm btn-outline-secondary" @click="selectedDrive = null">← Back</button>
          </div>
          <div class="table-responsive">
            <table class="table table-dark table-hover align-middle">
              <thead><tr>
                <th>Name</th><th>Dept</th><th>Status</th><th>Update Status</th>
              </tr></thead>
              <tbody>
                <tr v-for="app in applicants" :key="app.id">
                  <td>{{ app.student_name }}</td>
                  <td class="text-secondary small">{{ app.student_department }}</td>
                  <td><span class="badge" :class="`badge-${app.status}`">{{ app.status }}</span></td>
                  <td>
                    <select class="form-select form-select-sm bg-dark text-light border-secondary"
                            style="width:auto;"
                            @change="updateStatus(app.id, $event.target.value)">
                      <option value="">Change...</option>
                      <option v-for="s in ['applied','shortlisted','selected','rejected','waiting']"
                              :value="s" :key="s">{{ s }}</option>
                    </select>
                  </td>
                </tr>
                <tr v-if="applicants.length === 0">
                  <td colspan="4" class="text-center text-secondary">No applicants yet</td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>
      </div>

    </div>
  </div>
</template>


<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import api from '../api.js'
import { clearUser } from '../store.js'

const router = useRouter()

// State
const loading      = ref(true)
const company      = ref(null)
const dashData     = ref(null)
const drives       = ref([])
const activeTab    = ref('overview')
const showCreateForm = ref(false)
const creating     = ref(false)
const selectedDrive = ref(null)
const applicants   = ref([])
const error        = ref('')
const successMsg   = ref('')

// Drive creation form fields
const driveForm = ref({
  drive_name: '', job_title: '', job_description: '',
  salary: '', location: '', interview_type: 'In-person',
  min_cgpa: 0, application_deadline: ''
})
const branchesInput  = ref('')  // comma-separated branch string
const gradYearsInput = ref('')  // comma-separated year string

// Load dashboard on mount
onMounted(async () => {
  try {
    const data  = await api.getCompanyDashboard()
    company.value  = data.company
    dashData.value = data
    drives.value   = data.drives
  } catch (e) {
    error.value = 'Failed to load dashboard.'
  } finally {
    loading.value = false
  }
})

// Tab switching
async function switchTab(tab) {
  activeTab.value = tab
  if (tab === 'drives') {
    drives.value = await api.getCompanyDrives()
  }
}

// Create a new drive
async function createDrive() {
  creating.value = true
  error.value    = ''
  try {
    // Parse branch and grad year inputs
    const payload = {
      ...driveForm.value,
      branches: branchesInput.value ? branchesInput.value.split(',').map(s => s.trim()) : [],
      grad_years: gradYearsInput.value ? gradYearsInput.value.split(',').map(s => parseInt(s.trim())) : [],
    }
    await api.createDrive(payload)
    successMsg.value = 'Drive submitted for admin approval!'
    showCreateForm.value = false
    drives.value = await api.getCompanyDrives()
    setTimeout(() => { successMsg.value = '' }, 4000)
  } catch (e) {
    error.value = e.response?.data?.error || 'Failed to create drive.'
  } finally {
    creating.value = false
  }
}

// Close a drive
async function closeDrive(driveId) {
  await api.closeDrive(driveId)
  drives.value = await api.getCompanyDrives()
}

// View applicants for a specific drive
async function viewApplicants(drive) {
  selectedDrive.value = drive
  activeTab.value = 'applicants'
  const data = await api.getDriveApplications(drive.id)
  applicants.value = data.applications
}

// Update an applicant's status
async function updateStatus(appId, newStatus) {
  if (!newStatus) return
  try {
    await api.updateApplicationStatus(appId, newStatus)
    // Refresh the applicants list
    const data = await api.getDriveApplications(selectedDrive.value.id)
    applicants.value = data.applications
  } catch (e) {
    error.value = 'Failed to update status.'
  }
}

function logout() {
  clearUser()
  router.push('/')
}
</script>
