<script setup>
import { onMounted, ref } from 'vue';
import api from '@/api';

const company = ref(null);
const fetchCompanyProfile = async () => {
    try {
        const response = await api.get(`/company/details`);
        company.value = response.data;
    } catch (error) {
        console.error('Error fetching company profile:', error);
    }
};

onMounted(() => {
    fetchCompanyProfile();
});
</script>

<template>
    <div v-if="company">
        <h1>Company Profile</h1>
        <p><strong>User Id:</strong> {{ company.user_id }}</p>
        <p><strong>Company Id:</strong> {{ company.company_id }}</p>
        <p><strong>Company Name:</strong> {{ company.company_name }}</p>
        <p><strong>HR Contact:</strong> {{ company.hr_contact }}</p>
        <p><strong>Website:</strong> {{ company.website }}</p>
        <p><strong>Current Status:</strong> {{ company.status }}</p>
        <p><strong>Admin Remarks:</strong> {{ company.admin_remarks }}</p>
    
    
    </div>
    
    <div v-else>
        <p>Loading company profile...</p>
    </div>
</template>