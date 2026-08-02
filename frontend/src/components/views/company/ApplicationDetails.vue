<script setup>
import { onMounted, ref } from 'vue';
import api from '@/api';
import { useRoute } from 'vue-router';

const route = useRoute();
const application_id = route.query.application_id;
const drive_id = route.params.drive_id;
const application = ref(null);

const applicationFields = [
    { key: 'application_id', label: 'Application ID' },
    { key: 'drive_id', label: 'Drive ID' },
    { key: 'student_user_id', label: 'Student User ID' },
    { key: 'student_enrollment_no', label: 'Enrollment Number' },
    { key: 'student_full_name', label: 'Student Name' },
    { key: 'student_email', label: 'Student Email' },
    { key: 'student_department', label: 'Department' },
    { key: 'student_cgpa', label: 'CGPA' },
    { key: 'student_graduation_year', label: 'Graduation Year' },
    { key: 'status', label: 'Status' },
    { key: 'selected_at', label: 'Selected At' },
    { key: 'resume_file_path', label: 'Resume File Path' },
];

const displayValue = (value) => {
    if (value === null || value === undefined || value === '') {
        return 'Not set';
    }
    return value;
};

const fetchApplicationDetails = async (application_id) => {
    try {
        const response = await api.get(`/company/drives/${drive_id}/applications?application_id=${application_id}`);
        application.value = response.data;
    } catch (error) {
        console.error('Error fetching application details:', error);
    }
};

const updateStatus = async (application_id, status) => {
    try {
        const response = await api.put(`/company/drives/${drive_id}/applications/${application_id}/status`, { status });
        application.value.status = response.data.status;
    } catch (error) {
        console.error('Error updating application status:', error);
    }
};

const resetStatus = async () => {
    if (!application.value) {
        return;
    }

    await updateStatus(application.value.application_id, 'applied');
};

onMounted(() => {
    fetchApplicationDetails(application_id);
});
</script>

<template>
    <div>
        <h3>Application Details</h3>
        <div v-if="application">
            <div v-for="field in applicationFields" :key="field.key">
                <p>
                    <strong>{{ field.label }}:</strong> {{ displayValue(application[field.key]) }}
                </p>
            </div>
        </div>
    </div>

    <div v-if="application">
        <label for="status">Application Status:</label>
        <select id="status" v-model="application.status" @change="updateStatus(application.application_id, application.status)">
            <option value="shortlisted">Shortlisted</option>
            <option value="rejected">Rejected</option>
            <option value="selected">Selected</option>
            <option value="waiting">Waiting</option>
        </select>
        <button
            type="button"
            @click="resetStatus"
            :disabled="application.status === 'applied'"
        >
            Reset
        </button>
    </div>
</template>