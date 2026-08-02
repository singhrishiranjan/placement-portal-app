<script setup>
import { onMounted, ref } from 'vue';
import api from '@/api';
import { useRoute, useRouter } from 'vue-router';

const router = useRouter();
const route = useRoute();
const drive_id = route.params.drive_id;
const drive = ref(null);
const applications = ref([]);

const driveFields = [
    { key: 'company_user_id', label: 'Company ID' },
    { key: 'drive_id', label: 'Drive ID' },
    { key: 'job_title', label: 'Job Title' },
    { key: 'job_description', label: 'Job Description' },
    { key: 'eligibility_criteria', label: 'Eligibility Criteria' },
    { key: 'application_deadline', label: 'Application Deadline' },
    { key: 'status', label: 'Status' },
];

const displayValue = (value) => {
    if (value === null || value === undefined || value === '') {
        return 'Not set';
    }
    return value;
};

const fetchDriveDetails = async (drive_id) => {
    try {
        const response = await api.get(`/company/drives?drive_id=${drive_id}`);
        drive.value = response.data;
    } catch (error) {
        console.error('Error fetching drive details:', error);
    }
};

const fetchApplications = async (drive_id) => {
    try {
        const response = await api.get(`/company/drives/${drive_id}/applications`);
        applications.value = response.data;
    } catch (error) {
        console.error('Error fetching applications:', error);
    }
};

const reviewApplication = (application_id, drive_id) => {
    router.push(`/company/drive/${drive_id}/application?application_id=${application_id}`);
};

const changeDriveStatus = async (drive_id, status) => {
    try {
        const response = await api.put(`/company/drives/${drive_id}/status`, { status });
        drive.value.status = response.data.status;
    } catch (error) {
        console.error('Error marking drive as completed:', error);
    }
};

onMounted(() => {
    fetchDriveDetails(drive_id);
    fetchApplications(drive_id);
});
</script>


<template>
    <div v-if="drive">
        <button
            :disabled="drive.status === 'completed'"
            @click="changeDriveStatus(drive_id, 'completed')"
        >
            Mark Drive as Completed
        </button>
        <button
            :disabled="drive.status === 'ongoing'"
            @click="changeDriveStatus(drive_id, 'ongoing')"
        >
            Mark Drive as Ongoing
        </button>
    </div>

    <div>
        <h3>Drive Details</h3>
        <div v-if="drive">
            <div v-for="field in driveFields" :key="field.key">
                <p>
                    <strong>{{ field.label }}:</strong> {{ displayValue(drive[field.key]) }}
                </p>
            </div>
        </div>
    </div>

    <div>
        <h3><strong>Applications</strong></h3>
        <div v-if="applications.length > 0">
            <ul>
                <li v-for="application in applications" :key="application.application_id">
                    {{ application.student_full_name }} ({{ application.student_enrollment_no }}) - {{ application.status }}
                    <span v-if="application.selected_at"> - Selected: {{ application.selected_at }}</span>
                    <button @click="reviewApplication(application.application_id, application.drive_id)">Review Application</button>
                </li>
            </ul>
        </div>
    </div>
</template>