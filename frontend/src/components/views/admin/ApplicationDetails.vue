<script setup>
import { ref, onMounted } from 'vue';
import { useRoute } from 'vue-router';
import api from '@/api';

const route = useRoute();
const applicationId = route.params.application_id;

const application = ref(null);
const isUpdating = ref(false);

onMounted(async () => {
    try {
        const response = await api.get(`/admin/applications?application_id=${applicationId}`);
        application.value = response.data;
    } catch (error) {
        console.error('Failed to fetch application details:', error);
    }
});

</script>

<template>
    <div v-if="application">
        <h1>Application Details</h1>

        <p><strong>Application ID:</strong> {{ application.application_id }}</p>
        <p><strong>Student ID:</strong> {{ application.student_id }}</p>
        <p><strong>Drive ID:</strong> {{ application.drive_id }}</p>
        <p><strong>Status:</strong> {{ application.status }}</p>
        <p><strong>Applied On:</strong> {{ application.applied_on }}</p>
        <p><strong>Selected At:</strong> {{ application.selected_at || 'N/A' }}</p>

        <br>

    </div>

    <div v-else>
        <p>Loading application details...</p>
    </div>
</template>