<script setup>

import { onMounted, ref } from 'vue';
import api from '@/api';
import { useRoute } from 'vue-router';

const route = useRoute();
const application_id = route.query.application_id;
const drive_id = route.params.drive_id;
const application = ref(null);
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
            <p><strong>Application ID: </strong> {{ application.application_id }}</p>
            <p><strong>Drive ID: </strong> {{ application.drive_id }}</p>
            <p><strong>Student User ID: </strong> {{ application.student_user_id }}</p>
            <p><strong>Enrollment Number: </strong> {{ application.student_enrollment_no }}</p>
            <p><strong>Student Name: </strong> {{ application.student_full_name }}</p>
            <p><strong>Status: </strong> {{ application.status }}</p>
            <p><strong>Selected At: </strong> {{ application.selected_at || 'N/A' }}</p>
            <p><strong>Resume File Path: </strong> {{ application.resume_file_path }}</p>
        </div>
    </div>
    <!-- dropdown to change application status  -->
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