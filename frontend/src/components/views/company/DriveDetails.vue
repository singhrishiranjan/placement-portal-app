<script setup>

import { onMounted, ref } from 'vue';
import api from '@/api';
import { useRoute, useRouter } from 'vue-router';

const router = useRouter();
const route = useRoute();
const drive_id = route.params.drive_id;
const drive = ref(null);
const fetchDriveDetails = async (drive_id) => {
    try {
        const response = await api.get(`/company/drives?drive_id=${drive_id}`);
        drive.value = response.data;
    } catch (error) {
        console.error('Error fetching drive details:', error);
    }
};

const applications = ref([]);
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
        const response = await api.put(`/company/drives/${drive_id}/status`, { status: status });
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

    <!-- This is togle drive status from ongoing to completed -->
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
     
     <!-- This is to show drive details first -->
     
     <div>
        <h3>Drive Details</h3>
        <div v-if="drive">
            <p><strong>Company ID: </strong> {{ drive.company_user_id }}</p>
            <p><strong>Drive ID: </strong> {{ drive.drive_id }}</p>
            <p><strong>Job Title: </strong> {{ drive.job_title }}</p>
            <p><strong>Job Description: </strong> {{ drive.job_description }}</p>
            <p><strong>Eligibility Criteria: </strong> {{ drive.eligibility_criteria }}</p>
            <p><strong>Application Deadline: </strong> {{ drive.application_deadline }}</p>
            <p><strong>Status: </strong> {{ drive.status }}</p>
        </div>
     </div>
     
     <div>
         <h3><strong>Applications</strong></h3>
        <div v-if="applications.length > 0">
            <ul>
                <li v-for="application in applications" :key="applications.application_id">
                    {{ application.student_full_name }} ({{ application.student_enrollment_no }}) - {{ application.status }}<span v-if="application.selected_at"> - Selected: {{ application.selected_at }}</span> - <button @click="reviewApplication(application.application_id, application.drive_id)">Review Application</button>
                </li>
            </ul>
        </div>
     </div>

     
                                                                      

</template>