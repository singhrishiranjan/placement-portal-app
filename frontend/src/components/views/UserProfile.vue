<script setup>
import { useAuthStore } from '@/stores/auth';
import CompanyProfile from '@/components/views/company/CompanyProfile.vue'
import StudentProfile from '@/components/views/student/StudentProfile.vue'

const authStore = useAuthStore()
</script>

<template>
    <div>
        <StudentProfile v-if="authStore.user.role === 'student'" />
        <CompanyProfile v-else-if="authStore.user.role === 'company'" />
        <p v-else>Invalid user role</p>
    </div>
</template>