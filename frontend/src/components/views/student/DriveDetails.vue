<script setup>
import { onMounted, ref } from 'vue';
import { useRoute, useRouter } from 'vue-router';
import api from '@/api';

const route = useRoute();
const router = useRouter();
const driveId = route.params.drive_id;

const drive = ref(null);
const isSubmitting = ref(false);

const driveFields = [
    { key: 'company_name', label: 'Company' },
    { key: 'job_title', label: 'Job Title' },
    { key: 'job_description', label: 'Description' },
    { key: 'eligibility_criteria', label: 'Eligibility Criteria' },
    { key: 'application_deadline', label: 'Application Deadline' },
    { key: 'status', label: 'Status' },
    { key: 'application_status', label: 'Your Application Status' },
];

const displayValue = (value) => {
    if (value === null || value === undefined || value === '') {
        return 'Not set';
    }
    return value;
};

const loadDrive = async () => {
    try {
        const response = await api.get(`/student/drives/${driveId}`);
        drive.value = response.data;
    } catch (error) {
        console.error('Error fetching drive details:', error);
    }
};

const applyToDrive = async () => {
    isSubmitting.value = true;
    try {
        const response = await api.post(`/student/drives/${driveId}/apply`);
        drive.value.application_status = 'Applied';
        drive.value.has_applied = true;
        alert(response.data.message || 'Application submitted successfully!');
    } catch (error) {
        alert(error.response?.data?.error || 'An error occurred while applying for the drive.');
    } finally {
        isSubmitting.value = false;
    }
};

const goBack = () => {
    router.push('/student/dashboard');
};

onMounted(() => {
    loadDrive();
});
</script>

<template>
    <div>
        <button @click="goBack">Back to dashboard</button>

        <div v-if="drive">
            <h1>Drive Details</h1>

            <div v-for="field in driveFields" :key="field.key">
                <p>
                    <strong>{{ field.label }}:</strong> {{ displayValue(drive[field.key]) }}
                </p>
            </div>

            <p v-if="drive.selected_at"><strong>Selected At:</strong> {{ new Date(drive.selected_at).toLocaleString() }}</p>

            <button
                v-if="!drive.has_applied"
                :disabled="isSubmitting || drive.status !== 'ongoing'"
                @click="applyToDrive"
            >
                Apply to Drive
            </button>

            <p v-else>You have already applied to this drive.</p>
        </div>

        <p v-else>Loading drive details...</p>
    </div>
</template>