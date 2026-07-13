<script setup>

import { useRouter } from 'vue-router';
import { useAuthStore } from '@/stores/auth';
import CompanyProfile from '@/components/views/company/CompanyProfile.vue'
import StudentProfile from '@/components/views/student/StudentProfile.vue'

const router = useRouter()
const authStore = useAuthStore()
const logout = async () => {
    try {
        authStore.logout();
        router.push('/login');
    } catch (error) {
        console.error('Logout failed:', error);
    }
};





</script>

<template>
    <div>
        <StudentProfile v-if="authStore.user.role === 'student'" />
        <CompanyProfile v-else-if="authStore.user.role === 'company'" />
        <p v-else>Invalid user role</p>
    </div>
</template>