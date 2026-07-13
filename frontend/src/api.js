// src/api.js — All API Calls (Axios)
//
// This file is the single place where all HTTP requests to the backend live.
// Benefits:
//   - No repeated code in each component
//   - Easy to change the base URL if backend moves
//   - Automatic JWT token attachment and refresh logic
//
// Usage in any .vue file:
//   import api from '../api.js'
//   const data = await api.login({ email, password })

import axios from 'axios'

// Create an axios instance — all requests go to /api (proxied to Flask by Vite)
const http = axios.create({
  baseURL: '/api',
  headers: { 'Content-Type': 'application/json' }
})

// ── Request Interceptor ──────────────────────────────────────────
// Runs before EVERY request — attaches the JWT access token if we have one.
http.interceptors.request.use(config => {
  const token = localStorage.getItem('access_token')
  if (token) {
    config.headers['Authorization'] = `Bearer ${token}`
  }
  return config
})

// ── Response Interceptor ─────────────────────────────────────────
// Runs after EVERY response.
// If we get a 401 (token expired), try to refresh automatically.
http.interceptors.response.use(
  response => response,   // success — just return the response
  async error => {
    const original = error.config

    // If 401 and we haven't already retried
    if (error.response?.status === 401 && !original._retry) {
      original._retry = true
      const refreshToken = localStorage.getItem('refresh_token')

      if (refreshToken) {
        try {
          // Get a new access token using the refresh token
          const res = await axios.post('/api/auth/refresh', {}, {
            headers: { 'Authorization': `Bearer ${refreshToken}` }
          })
          localStorage.setItem('access_token', res.data.access_token)
          // Retry the original request with the new token
          original.headers['Authorization'] = `Bearer ${res.data.access_token}`
          return http(original)
        } catch (refreshError) {
          // Refresh failed — clear storage and redirect to login
          localStorage.clear()
          window.location.href = '/'
        }
      }
    }

    return Promise.reject(error)
  }
)


// ── Auth ──────────────────────────────────────────────────────────

const api = {
  // Login — returns { access_token, refresh_token, user }
  login(credentials) {
    return http.post('/auth/login', credentials).then(r => r.data)
  },

  // Register — returns success message
  register(userData) {
    return http.post('/auth/register', userData).then(r => r.data)
  },

  // Get currently logged-in user info
  getMe() {
    return http.get('/auth/me').then(r => r.data)
  },


  // ── Admin ──────────────────────────────────────────────────────

  // Dashboard stats
  getAdminDashboard() {
    return http.get('/admin/dashboard').then(r => r.data)
  },

  // Companies
  getCompanies(search = '') {
    return http.get('/admin/companies', { params: { search } }).then(r => r.data)
  },
  approveCompany(id, action) {
    return http.patch(`/admin/companies/${id}/approve`, { action }).then(r => r.data)
  },
  blacklistCompany(id, blacklist) {
    return http.patch(`/admin/companies/${id}/blacklist`, { blacklist }).then(r => r.data)
  },

  // Students
  getStudents(search = '') {
    return http.get('/admin/students', { params: { search } }).then(r => r.data)
  },
  blacklistStudent(id, blacklist) {
    return http.patch(`/admin/students/${id}/blacklist`, { blacklist }).then(r => r.data)
  },

  // Drives (admin)
  getAdminDrives(status = '', search = '') {
    return http.get('/admin/drives', { params: { status, search } }).then(r => r.data)
  },
  approveDrive(id, action) {
    return http.patch(`/admin/drives/${id}/approve`, { action }).then(r => r.data)
  },

  // Applications (admin)
  getAdminApplications() {
    return http.get('/admin/applications').then(r => r.data)
  },


  // ── Company ────────────────────────────────────────────────────

  getCompanyDashboard() {
    return http.get('/company/dashboard').then(r => r.data)
  },
  getCompanyProfile() {
    return http.get('/company/profile').then(r => r.data)
  },
  updateCompanyProfile(data) {
    return http.put('/company/profile', data).then(r => r.data)
  },
  createDrive(data) {
    return http.post('/company/drives', data).then(r => r.data)
  },
  getCompanyDrives() {
    return http.get('/company/drives').then(r => r.data)
  },
  closeDrive(id) {
    return http.patch(`/company/drives/${id}/close`).then(r => r.data)
  },
  getDriveApplications(driveId) {
    return http.get(`/company/drives/${driveId}/applications`).then(r => r.data)
  },
  updateApplicationStatus(appId, status) {
    return http.patch(`/company/applications/${appId}/status`, { status }).then(r => r.data)
  },


  // ── Student ────────────────────────────────────────────────────

  getStudentDashboard() {
    return http.get('/student/dashboard').then(r => r.data)
  },
  getStudentProfile() {
    return http.get('/student/profile').then(r => r.data)
  },
  updateStudentProfile(data) {
    return http.put('/student/profile', data).then(r => r.data)
  },
  uploadResume(formData) {
    // multipart/form-data for file upload
    return http.post('/student/profile/resume', formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    }).then(r => r.data)
  },
  getDrives(search = '', eligibleOnly = false) {
    return http.get('/student/drives', { params: { search, eligible_only: eligibleOnly } }).then(r => r.data)
  },
  applyToDrive(driveId) {
    return http.post(`/student/drives/${driveId}/apply`).then(r => r.data)
  },
  getMyApplications() {
    return http.get('/student/applications').then(r => r.data)
  },
  getHistory() {
    return http.get('/student/history').then(r => r.data)
  },
  exportCsv() {
    return http.post('/student/export/csv').then(r => r.data)
  },
}

export default api
