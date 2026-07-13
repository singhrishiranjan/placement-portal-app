<script setup>
import { onMounted, ref } from 'vue';
import { useRoute, useRouter } from 'vue-router';
import api from '@/api';

const route = useRoute();
const router = useRouter();
const companyId = route.params.company_id;

const organisation = ref(null);
const loadOrganisation = async () => {
    try {
        const response = await api.get(`/student/organisations/${companyId}`);
        organisation.value = response.data;
    } catch (error) {
        console.error('Error fetching organisation details:', error);
    }
};

const viewDriveDetails = (driveId) => {
    router.push({ name: 'student-drive-details', params: { drive_id: driveId } });
};

const goBack = () => {
    router.push('/student/dashboard');
};

onMounted(() => {
    loadOrganisation();
});
</script>

<template>
    <div>
        <button @click="goBack">Back to dashboard</button>

        <div v-if="organisation">
            <h1>{{ organisation.company_name }}</h1>
            <p>Explore the company profile and ongoing drives below.</p>
            <p>Status: {{ organisation.status }}</p>

            <h2>Details</h2>
            <ul>
                <li>Website: {{ organisation.website || 'N/A' }}</li>
                <li>HR contact: {{ organisation.hr_contact || 'N/A' }}</li>
                <li>Company ID: {{ organisation.company_id }}</li>
            </ul>

            <h2>Ongoing Drives</h2>
            <p v-if="organisation.ongoing_drives.length === 0">No ongoing drives at the moment.</p>
            <ul v-else>
                <li v-for="drive in organisation.ongoing_drives" :key="drive.drive_id">
                    <p>
                        {{ drive.job_title }} - Deadline: {{ new Date(drive.application_deadline).toLocaleDateString() }} - {{
                            drive.eligibility_criteria || 'No additional eligibility criteria listed.'
                        }}
                    </p>
                    <button @click="viewDriveDetails(drive.drive_id)">View Details</button>
                </li>
            </ul>
        </div>

        <p v-else>Loading organisation details...</p>
    </div>
</template>