<script setup>
import { ref, onMounted } from 'vue'
import axios from 'axios'

const apiMessage = ref('Attempting connection...')

onMounted(async () => {
  try {
    const response = await axios.get('http://localhost:5000/api/status')
    apiMessage.value = response.data.message
  } catch (error) {
    console.error("Connection failed:", error)
    apiMessage.value = "Failed to connect. Check CORS and server status."
  }
})
</script>

<template>
  <div class="container mt-5">
    <h2>System Status</h2>
    <p>{{ apiMessage }}</p>
  </div>
</template>