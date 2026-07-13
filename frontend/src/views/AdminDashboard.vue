<!--
  AdminDashboard.vue — Admin control panel
  
  Tabs:
    Overview    → Stats + quick actions
    Companies   → Approve/reject/blacklist companies
    Students    → View/blacklist students
    Drives      → Approve/reject drives
    Applications → View all applications
-->

<template>
  <div style="min-height: 100vh; background: #0f0f1a;">

    <!-- Navbar -->
    <nav class="navbar navbar-dark px-4 py-3" style="background: #1a1a2e; border-bottom: 1px solid #2d2d4e;">
      <span class="navbar-brand fw-bold" style="color: #6c63ff;">🎓 PlaceMe</span>
      <div class="d-flex align-items-center gap-3">
        <span class="text-secondary small">🛡️ Admin</span>
        <button class="btn btn-sm btn-outline-secondary" @click="logout">Logout</button>
      </div>
    </nav>

    <div class="container-fluid p-4">

      <h4 class="text-white mb-1">Admin Dashboard</h4>
      <p class="text-secondary mb-4">Manage students, companies, and placement drives</p>

      <!-- Stats cards -->
      <div class="row g-3 mb-4" v-if="stats">
        <div class="col" v-for="(val, key) in statCards" :key="key">
          <div class="card text-center p-3">
            <div class="fs-1">{{ val.icon }}</div>
            <div class="fs-3 fw-bold" style="color: #6c63ff;">{{ stats[val.field] ?? 0 }}</div>
            <div class="text-secondary small text-uppercase">{{ val.label }}</div>
          </div>
        </div>
      </div>

      <!-- Tab navigation -->
      <ul class="nav nav-tabs mb-4" style="border-color: #2d2d4e;">
        <li class="nav-item" v-for="tab in tabs" :key="tab.id">
          <button
            class="nav-link"
            :class="activeTab === tab.id ? 'active text-white' : 'text-secondary'"
            :style="activeTab === tab.id ? 'background:#1a1a2e; border-color:#2d2d4e #2d2d4e #1a1a2e;' : 'border-color:transparent;'"
            @click="activeTab = tab.id; loadTab(tab.id)"
          >
            {{ tab.label }}
          </button>
        </li>
      </ul>

      <!-- Loading spinner -->
      <div v-if="tabLoading" class="text-center py-4">
        <div class="spinner-border text-primary"></div>
      </div>

      <!-- ── Overview Tab ── -->
      <div v-else-if="activeTab === 'overview'">
        <div class="row g-3">
          <div class="col-md-6">
            <div class="card p-3">
              <h6 class="text-white mb-3">Quick Actions</h6>
              <button class="btn btn-primary w-100 mb-2" @click="activeTab = 'companies'; loadTab('companies')">
                🏢 Manage Companies
              </button>
              <button class="btn btn-outline-secondary w-100 mb-2" @click="activeTab = 'drives'; loadTab('drives')">
                📋 Manage Drives
              </button>
              <button class="btn btn-outline-secondary w-100 mb-2" @click="activeTab = 'students'; loadTab('students')">
                👥 View Students
              </button>
              <button class="btn btn-outline-secondary w-100" @click="activeTab = 'applications'; loadTab('applications')">
                📩 All Applications
              </button>
            </div>
          </div>
          <div class="col-md-6">
            <div class="card p-3">
              <h6 class="text-white mb-3">Pending Reviews</h6>
              <div v-if="stats && (stats.pending_companies > 0 || stats.pending_drives > 0)">
                <div v-if="stats.pending_companies > 0" class="alert alert-warning py-2 mb-2">
                  ⚠️ {{ stats.pending_companies }} company registrations pending approval
                </div>
                <div v-if="stats.pending_drives > 0" class="alert alert-warning py-2">
                  ⚠️ {{ stats.pending_drives }} drives pending approval
                </div>
              </div>
              <div v-else class="alert alert-success py-2">✅ No pending reviews — all clear!</div>
            </div>
          </div>
        </div>
      </div>

      <!-- ── Companies Tab ── -->
      <div v-else-if="activeTab === 'companies'">
        <div class="d-flex gap-2 mb-3">
          <input v-model="search" type="text" class="form-control bg-dark text-light border-secondary"
                 placeholder="Search companies..." style="max-width: 300px;"
                 @input="searchCompanies" />
        </div>
        <div class="table-responsive">
          <table class="table table-dark table-hover align-middle">
            <thead><tr>
              <th>Company</th><th>Email</th><th>Status</th><th>Blacklisted</th><th>Actions</th>
            </tr></thead>
            <tbody>
              <tr v-for="c in companies" :key="c.id">
                <td>{{ c.company_name }}</td>
                <td class="text-secondary small">{{ c.email }}</td>
                <td>
                  <span class="badge" :class="`badge-${c.approval_status}`">
                    {{ c.approval_status }}
                  </span>
                </td>
                <td>
                  <span v-if="c.is_blacklisted" class="badge bg-danger">Blacklisted</span>
                  <span v-else class="text-secondary small">No</span>
                </td>
                <td>
                  <div class="d-flex gap-1 flex-wrap">
                    <button v-if="c.approval_status === 'pending'"
                      class="btn btn-sm btn-success" @click="approveCompany(c.id, 'approved')">Approve</button>
                    <button v-if="c.approval_status === 'pending'"
                      class="btn btn-sm btn-danger" @click="approveCompany(c.id, 'rejected')">Reject</button>
                    <button v-if="!c.is_blacklisted"
                      class="btn btn-sm btn-warning" @click="toggleBlacklist('company', c.id, true)">Blacklist</button>
                    <button v-else
                      class="btn btn-sm btn-outline-success" @click="toggleBlacklist('company', c.id, false)">Reinstate</button>
                  </div>
                </td>
              </tr>
              <tr v-if="companies.length === 0">
                <td colspan="5" class="text-center text-secondary">No companies found</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>

      <!-- ── Students Tab ── -->
      <div v-else-if="activeTab === 'students'">
        <div class="d-flex gap-2 mb-3">
          <input v-model="search" type="text" class="form-control bg-dark text-light border-secondary"
                 placeholder="Search students..." style="max-width: 300px;"
                 @input="searchStudents" />
        </div>
        <div class="table-responsive">
          <table class="table table-dark table-hover align-middle">
            <thead><tr>
              <th>Name</th><th>Department</th><th>CGPA</th><th>Grad Year</th><th>Blacklisted</th><th>Actions</th>
            </tr></thead>
            <tbody>
              <tr v-for="s in students" :key="s.id">
                <td>{{ s.full_name || s.username }}</td>
                <td>{{ s.department || '—' }}</td>
                <td>{{ s.cgpa }}</td>
                <td>{{ s.graduation_year || '—' }}</td>
                <td>
                  <span v-if="s.is_blacklisted" class="badge bg-danger">Yes</span>
                  <span v-else class="text-secondary small">No</span>
                </td>
                <td>
                  <button v-if="!s.is_blacklisted" class="btn btn-sm btn-warning"
                    @click="toggleBlacklist('student', s.id, true)">Blacklist</button>
                  <button v-else class="btn btn-sm btn-outline-success"
                    @click="toggleBlacklist('student', s.id, false)">Reinstate</button>
                </td>
              </tr>
              <tr v-if="students.length === 0">
                <td colspan="6" class="text-center text-secondary">No students found</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>

      <!-- ── Drives Tab ── -->
      <div v-else-if="activeTab === 'drives'">
        <div class="table-responsive">
          <table class="table table-dark table-hover align-middle">
            <thead><tr>
              <th>Drive</th><th>Company</th><th>Job Title</th><th>Status</th><th>Actions</th>
            </tr></thead>
            <tbody>
              <tr v-for="d in drives" :key="d.id">
                <td>{{ d.drive_name }}</td>
                <td class="text-secondary small">{{ d.company_name }}</td>
                <td>{{ d.job_title }}</td>
                <td>
                  <span class="badge" :class="`badge-${d.status}`">{{ d.status }}</span>
                </td>
                <td>
                  <div class="d-flex gap-1" v-if="d.status === 'pending'">
                    <button class="btn btn-sm btn-success" @click="approveDrive(d.id, 'approved')">Approve</button>
                    <button class="btn btn-sm btn-danger"  @click="approveDrive(d.id, 'rejected')">Reject</button>
                  </div>
                  <span v-else class="text-secondary small">—</span>
                </td>
              </tr>
              <tr v-if="drives.length === 0">
                <td colspan="5" class="text-center text-secondary">No drives found</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>

      <!-- ── Applications Tab ── -->
      <div v-else-if="activeTab === 'applications'">
        <div class="table-responsive">
          <table class="table table-dark table-hover align-middle">
            <thead><tr>
              <th>Student</th><th>Company</th><th>Drive</th><th>Status</th><th>Applied</th>
            </tr></thead>
            <tbody>
              <tr v-for="a in applications" :key="a.id">
                <td>{{ a.student_name }}</td>
                <td class="text-secondary small">{{ a.company_name }}</td>
                <td>{{ a.drive_name }}</td>
                <td>
                  <span class="badge" :class="`badge-${a.status}`">{{ a.status }}</span>
                </td>
                <td class="text-secondary small">{{ new Date(a.applied_at).toLocaleDateString() }}</td>
              </tr>
              <tr v-if="applications.length === 0">
                <td colspan="5" class="text-center text-secondary">No applications yet</td>
              </tr>
            </tbody>
          </table>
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

// Tab state
const activeTab  = ref('overview')
const tabLoading = ref(false)

// Data loaded from API
const stats        = ref(null)
const companies    = ref([])
const students     = ref([])
const drives       = ref([])
const applications = ref([])
const search       = ref('')

// Stat card definitions (label, icon, which field from the API response)
const statCards = [
  { label: 'Students',    icon: '👥', field: 'total_students'    },
  { label: 'Companies',   icon: '🏢', field: 'total_companies'   },
  { label: 'Drives',      icon: '📋', field: 'total_drives'      },
  { label: 'Pending Co.', icon: '⏳', field: 'pending_companies' },
  { label: 'Pending Drives', icon: '🔍', field: 'pending_drives' },
  { label: 'Applications', icon: '📩', field: 'total_applications' },
]

const tabs = [
  { id: 'overview',      label: 'Overview'      },
  { id: 'companies',     label: 'Companies'     },
  { id: 'students',      label: 'Students'      },
  { id: 'drives',        label: 'Drives'        },
  { id: 'applications',  label: 'Applications'  },
]

// Load dashboard stats on mount
onMounted(async () => {
  try {
    stats.value = await api.getAdminDashboard()
  } catch (e) {
    console.error('Failed to load dashboard stats', e)
  }
})

// Load the right data when a tab is clicked
async function loadTab(tab) {
  tabLoading.value = true
  try {
    if (tab === 'companies')    companies.value    = await api.getCompanies()
    if (tab === 'students')     students.value     = await api.getStudents()
    if (tab === 'drives')       drives.value       = await api.getAdminDrives()
    if (tab === 'applications') applications.value = await api.getAdminApplications()
  } finally {
    tabLoading.value = false
  }
}

// Search handlers
async function searchCompanies() {
  companies.value = await api.getCompanies(search.value)
}
async function searchStudents() {
  students.value = await api.getStudents(search.value)
}

// Company approval
async function approveCompany(id, action) {
  await api.approveCompany(id, action)
  companies.value = await api.getCompanies()
  stats.value     = await api.getAdminDashboard()
}

// Drive approval
async function approveDrive(id, action) {
  await api.approveDrive(id, action)
  drives.value = await api.getAdminDrives()
  stats.value  = await api.getAdminDashboard()
}

// Blacklist / reinstate
async function toggleBlacklist(type, id, blacklist) {
  if (type === 'company') {
    await api.blacklistCompany(id, blacklist)
    companies.value = await api.getCompanies()
  } else {
    await api.blacklistStudent(id, blacklist)
    students.value = await api.getStudents()
  }
}

// Logout
function logout() {
  clearUser()
  router.push('/')
}
</script>
