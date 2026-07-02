<script setup>

import { useRouter } from 'vue-router';
import { useAuthStore } from '@/stores/auth';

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
        <h1>
            Student Dashboard
        </h1>
    </div>
    <div>
        <button @click="logout">Logout</button>
    </div>
</template>