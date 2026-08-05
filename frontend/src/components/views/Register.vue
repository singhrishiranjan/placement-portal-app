<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import api from '@/api'

const role = ref('student')
const username = ref('')
const password = ref('')
const fullName = ref('')
const enrollmentNo = ref('')
const companyName = ref('')


const isLoading = ref(false)
const message = ref('')
const isError = ref(false)
const router = useRouter()


const handleRegister = async () => {
  isLoading.value = true
  message.value = ''
  isError.value = false

  try {
    let endpoint = ''
    let payload = {
      username: username.value.trim(),
      password: password.value
    }

    if (role.value === 'student') {
      endpoint = '/auth/student/register'
      payload.full_name = fullName.value.trim()
      payload.enrollment_no = enrollmentNo.value.trim()
      if (!/^\d{6}$/.test(payload.enrollment_no)) {
        throw new Error('Enrollment number must be a six digit number.')
      }
      if (!payload.full_name) {
        throw new Error('Full name cannot be empty.')
      }
    } else if (role.value === 'company') {
      endpoint = '/auth/company/register'
      payload.company_name = companyName.value.trim()
      if (!payload.company_name) {
        throw new Error('Company name cannot be empty.')
      }
    }

    const response = await api.post(endpoint, payload)
    
    message.value = response.data.message
    
    username.value = ''
    password.value = ''
    fullName.value = ''
    enrollmentNo.value = ''
    companyName.value = ''
    
    router.push('/login')

  } catch (error) {
    isError.value = true
    if (error.response && error.response.data) {
      message.value = error.response.data.message
    } else if (error instanceof Error) {
      message.value = error.message
    } else {
      message.value = "An error occurred connecting to the server."
    }
  } finally {
    isLoading.value = false
  }
}
</script>

<template>
  <div class="register-page bg-dark text-white min-vh-100 d-flex align-items-center justify-content-center p-3 p-md-5">
    <div class="register-container container-fluid px-3 px-md-5">
      <div class="row align-items-center justify-content-between g-4">
        
        <div class="col-12 col-lg-7 text-center text-lg-start pe-lg-4">
          <h1 class="brand-title fw-bold text-light mb-0">
            CampusConnect
          </h1>
        </div>

        <div class="col-12 col-lg-5 d-flex justify-content-center justify-content-lg-end">
          <div class="card register-card bg-white text-dark rounded-4 shadow-lg p-4 p-sm-5 w-100">
            <h3 class="text-center mb-4 text-secondary fs-4">Register</h3>

            <div v-if="message" class="alert" :class="isError ? 'alert-danger' : 'alert-success'" role="alert">
              {{ message }}
            </div>

            <form @submit.prevent="handleRegister">
              <div class="mb-4">
                <label class="form-label text-start d-block fw-medium">Select role</label>
                <div class="d-flex gap-3">
                  <div class="form-check">
                    <input class="form-check-input" type="radio" id="roleStudent" value="student" v-model="role">
                    <label class="form-check-label" for="roleStudent">Student</label>
                  </div>
                  <div class="form-check">
                    <input class="form-check-input" type="radio" id="roleCompany" value="company" v-model="role">
                    <label class="form-check-label" for="roleCompany">Company</label>
                  </div>
                </div>
              </div>

              <div class="mb-3">
                <label for="username" class="form-label text-start d-block fw-medium">Username</label>
                <input
                  type="text"
                  class="form-control form-control-lg fs-6"
                  id="username"
                  v-model="username"
                  placeholder="Enter a username"
                  required
                >
              </div>

              <div class="mb-3">
                <label for="password" class="form-label text-start d-block fw-medium">Password</label>
                <input
                  type="password"
                  class="form-control form-control-lg fs-6"
                  id="password"
                  v-model="password"
                  placeholder="Enter a password"
                  required
                >
              </div>

              <div v-if="role === 'student'" class="mb-3">
                <label for="fullName" class="form-label text-start d-block fw-medium">Full Name</label>
                <input
                  type="text"
                  class="form-control form-control-lg fs-6"
                  id="fullName"
                  v-model="fullName"
                  placeholder="Enter your full name"
                  :required="role === 'student'"
                >
              </div>

              <div v-if="role === 'student'" class="mb-4">
                <label for="enrollmentNo" class="form-label text-start d-block fw-medium">Enrollment Number</label>
                <input
                  type="text"
                  class="form-control form-control-lg fs-6"
                  id="enrollmentNo"
                  v-model="enrollmentNo"
                  placeholder="Enter 6-digit enrollment number"
                  :required="role === 'student'"
                  pattern="[0-9]{6}"
                  minlength="6"
                  maxlength="6"
                  inputmode="numeric"
                >
              </div>

              <div v-if="role === 'company'" class="mb-4">
                <label for="companyName" class="form-label text-start d-block fw-medium">Company Name</label>
                <input
                  type="text"
                  class="form-control form-control-lg fs-6"
                  id="companyName"
                  v-model="companyName"
                  placeholder="Enter company name"
                  :required="role === 'company'"
                >
              </div>

              <div class="d-grid">
                <button type="submit" class="btn btn-primary btn-lg fs-6 fw-semibold" :disabled="isLoading">
                  <span v-if="isLoading" class="spinner-border spinner-border-sm me-2" role="status" aria-hidden="true"></span>
                  {{ isLoading ? 'Registering...' : 'Register' }}
                </button>
              </div>
            </form>

            <div class="text-center mt-3">
              <small class="text-muted">
                Already have an account?
                <router-link to="/login" class="text-primary text-decoration-none fw-semibold">Login here</router-link>
              </small>
            </div>
          </div>
        </div>

      </div>
    </div>
  </div>
</template>

<style scoped>
.register-container {
  max-width: 1300px;
}

.register-card {
  max-width: 480px;
}

.brand-title {
  font-size: clamp(2.5rem, 6.5vw, 5.5rem);
  letter-spacing: -1.5px;
  line-height: 1.05;
}
</style>