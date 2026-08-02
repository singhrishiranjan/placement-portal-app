<script setup>
import { ref } from 'vue'
import axios from 'axios'
import { useRouter } from 'vue-router'

// Form state
const role = ref('student') // Default to student
const username = ref('')
const password = ref('')
const fullName = ref('')
const enrollmentNo = ref('')
const companyName = ref('')

// UI state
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
      endpoint = 'http://localhost:5000/api/auth/student/register'
      payload.full_name = fullName.value.trim()
      payload.enrollment_no = enrollmentNo.value.trim()
      if (!/^\d{6}$/.test(payload.enrollment_no)) {
        throw new Error('Enrollment number must be a six digit number.')
      }
      if (!payload.full_name) {
        throw new Error('Full name cannot be empty.')
      }
    } else if (role.value === 'company') {
      endpoint = 'http://localhost:5000/api/auth/company/register'
      payload.company_name = companyName.value.trim()
      if (!payload.company_name) {
        throw new Error('Company name cannot be empty.')
      }
    }

    // 2. Send the POST request to Flask
    const response = await axios.post(endpoint, payload)
    
    // 3. Handle Success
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
<div>
<h3>Register</h3>

<!-- Success/Error Message Alert -->
<div v-if="message">
    {{ message }}
</div>

<form @submit.prevent="handleRegister">
    
    <!-- Role Selection -->
    <div>
    <div>
        <input type="radio" id="roleStudent" value="student" v-model="role">
        <label for="roleStudent">Student</label>
    </div>
    <div>
        <input type="radio" id="roleCompany" value="company" v-model="role">
        <label for="roleCompany">Company</label>
    </div>
    </div>

    <!-- Common Fields -->
    <div>
    <label for="username">Username</label>
    <input type="text" id="username" v-model="username" required>
    </div>

    <div>
    <label for="password">Password</label>
    <input type="password" id="password" v-model="password" required>
    </div>

    <!-- Conditional Field: Student -->
    <div v-if="role === 'student'">
    <label for="fullName">Full Name</label>
    <input type="text" id="fullName" v-model="fullName" :required="role === 'student'">
    </div>

    <div v-if="role === 'student'">
    <label for="enrollmentNo">Enrollment Number</label>
    <input type="text" id="enrollmentNo" v-model="enrollmentNo" :required="role === 'student'" pattern="[0-9]{6}" minlength="6" maxlength="6" inputmode="numeric">
    </div>

    <!-- Conditional Field: Company -->
    <div v-if="role === 'company'">
    <label for="companyName">Company Name</label>
    <input type="text" id="companyName" v-model="companyName" :required="role === 'company'">
    </div>

    <div>
    <button type="submit" :disabled="isLoading">
        {{ isLoading ? 'Registering...' : 'Register' }}
    </button>
    </div>
</form>

<div>
    <small>Already have an account? <router-link to="/login">Login here</router-link></small>
</div>
</div>
</template>