<script setup>
import { onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

const username = ref('')
const password = ref('')
const isLoading = ref(false)

const router = useRouter()
const authStore = useAuthStore()

const redirectToDashboard = (role) => {
  if (role === 'admin') {
    router.replace('/admin')
  } else if (role === 'company') {
    router.replace('/company/dashboard')
  } else if (role === 'student') {
    router.replace('/student/dashboard')
  }
}

onMounted(() => {
  if (authStore.isLoggedIn && authStore.user?.role) {
    redirectToDashboard(authStore.user.role)
  }
})

const handleLogin = async () => {
  isLoading.value = true

  try {
    await authStore.login({
      username: username.value,
      password: password.value
    })

    const role = authStore.user.role
    redirectToDashboard(role)
  } catch (error) {
    const message = error.response?.data?.message || 'An error occurred connecting to the server.'
    window.alert(message)
  } finally {
    isLoading.value = false
  }
}
</script>

<template>
  <div class="login-page bg-dark text-white min-vh-100 d-flex flex-column justify-content-center align-items-center p-3">
    <h1 class="brand-title fw-bold text-center text-light mt-n5 mb-4">
      CampusConnect
    </h1>

    <div class="card login-card bg-white text-dark rounded-4 shadow-lg p-4 p-sm-5 w-100">
      <h3 class="text-center mb-4 text-secondary fs-4">Login</h3>

      <form @submit.prevent="handleLogin">
        <div class="mb-3">
          <label for="username" class="form-label text-start d-block fw-medium">Username</label>
          <input 
            type="text" 
            class="form-control form-control-lg fs-6" 
            id="username" 
            v-model="username" 
            placeholder="Enter your username"
            required
          >
        </div>

        <div class="mb-4">
          <label for="password" class="form-label text-start d-block fw-medium">Password</label>
          <input 
            type="password" 
            class="form-control form-control-lg fs-6" 
            id="password" 
            v-model="password" 
            placeholder="Enter your password"
            required
          >
        </div>

        <div class="d-grid mb-3">
          <button type="submit" class="btn btn-primary btn-lg fs-6 fw-semibold" :disabled="isLoading">
            <span v-if="isLoading" class="spinner-border spinner-border-sm me-2" role="status" aria-hidden="true"></span>
            {{ isLoading ? 'Logging in...' : 'Login' }}
          </button>
        </div>
      </form>

      <div class="text-center mt-2">
        <small class="text-muted">
          Don't have an account? 
          <router-link to="/register" class="text-primary text-decoration-none fw-semibold">Register here</router-link>
        </small>
      </div>
    </div>

  </div>
</template>

<style scoped>
.login-card {
  max-width: 420px;
}

.brand-title {
  font-size: clamp(2.5rem, 8vw, 5.5rem);
  letter-spacing: -1px;
  line-height: 1.1;
}

.mt-n5 {
  margin-top: -2.5rem;
}

@media (max-height: 650px) {
  .mt-n5 {
    margin-top: 0;
  }
}
</style>