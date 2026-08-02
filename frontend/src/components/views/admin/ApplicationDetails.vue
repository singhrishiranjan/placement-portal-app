<script setup>
import { ref, onMounted } from 'vue';
import { useRoute } from 'vue-router';
import api from '@/api';

const route = useRoute();
const applicationId = route.params.application_id;

const application = ref(null);
const isUpdating = ref(false);

const applicationFields = [
    { key: 'application_id', label: 'Application ID' },
    { key: 'student_id', label: 'Student ID' },
    { key: 'drive_id', label: 'Drive ID' },
    { key: 'status', label: 'Status' },
    { key: 'applied_on', label: 'Applied On' },
    { key: 'selected_at', label: 'Selected At' },
];

const displayValue = (value) => {
    if (value === null || value === undefined || value === '') {
        return 'Not set';
    }
    return value;
};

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

        <div v-for="field in applicationFields" :key="field.key">
            <p>
                <strong>{{ field.label }}:</strong> {{ displayValue(application[field.key]) }}
            </p>
        </div>

        <br>
    </div>

    <div v-else>
        <p>Loading application details...</p>
    </div>
</template>