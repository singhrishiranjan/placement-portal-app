<script setup>
import { ref, onMounted } from 'vue'
import axios from 'axios'
import { useAuthStore } from './stores/auth'
import api from './api'

// Uncomment to check whether Flask and Vue are successfully connecting
// const apiMessage = ref('Attempting connection...')

// onMounted(async () => {
//   try {
//     const response = await api.get('/status')
//     apiMessage.value = response.data.message
//   } catch (error) {
//     console.error('Connection failed:', error)
//     apiMessage.value = 'Failed to connect. Check CORS and server status.'
//   }
// })

const authStore = useAuthStore()
onMounted(async () => {
  await authStore.checkAuth()
})
</script>

<template>
  <div>
    <!-- <div>{{ apiMessage }}</div> -->
    <router-view />
  </div>
</template>