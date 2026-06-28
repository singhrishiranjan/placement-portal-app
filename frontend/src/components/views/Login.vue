<script setup>
import { ref } from 'vue'
import axios from 'axios'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

const username = ref('')
const password = ref('')
const errorMessage = ref('')
const isLoading = ref(false)

const router = useRouter()
const authStore = useAuthStore()

const handleLogin = async () => {
  isLoading.value = true
  errorMessage.value = ''

  try {
    await authStore.login({
      username: username.value,
      password: password.value
    })

    const role = authStore.user.role
    if (role === 'admin') {
      router.push('/admin/dashboard')
    } else if (role === 'company') {
      router.push('/company/dashboard')
    } else if (role === 'student') {
      router.push('/student/dashboard')
    }

  } catch (error) {
    if (error.response && error.response.data) {
      errorMessage.value = error.response.data.message
    } else {
      errorMessage.value = "An error occurred connecting to the server."
    }
  } finally {
    isLoading.value = false
  }
}
</script>

<template>
  <div>
    <h3>Login</h3>

    <div v-if="errorMessage" role="alert">
      {{ errorMessage }}
    </div>

    <form @submit.prevent="handleLogin">
      <div>
        <label for="username">Username</label>
        <input type="text" id="username" v-model="username" required>
      </div>

      <div>
        <label for="password">Password</label>
        <input type="password" id="password" v-model="password" required>
      </div>

      <div>
        <button type="submit" :disabled="isLoading">
          <span v-if="isLoading" role="status" aria-hidden="true"></span>
          {{ isLoading ? 'Logging in...' : 'Login' }}
        </button>
      </div>
    </form>

    <div>
      <small>Don't have an account? <router-link to="/register">Register here</router-link></small>
    </div>
  </div>
</template>


