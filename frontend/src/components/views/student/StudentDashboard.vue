<script setup>

import { useRouter } from 'vue-router';
import { useAuthStore } from '@/stores/auth';
import { onMounted, ref } from 'vue';
import api from '@/api';

const router = useRouter();
const authStore = useAuthStore();
const organisations = ref([]);
const appliedDrives = ref([]);
const recentDrives = ref([]);
const isLoading = ref(false);

const formatDate = (value) => {
    if (!value) {
        return 'N/A';
    }

    return new Date(value).toLocaleString();
};

const logout = async () => {
    try {
        await authStore.logout();
        router.replace('/login');
    } catch (error) {
        console.error('Logout failed:', error);
    }
};

const fetchOrganisations = async () => {
    try {
        const response = await api.get('/student/organisations?count=5');
        organisations.value = response.data;
    } catch (error) {
        console.error('Error fetching organisations:', error);
    }
};

const fetchAppliedDrives = async () => {
    try {
        const response = await api.get('/student/applications');
        appliedDrives.value = response.data;
    } catch (error) {
        console.error('Error fetching applied drives:', error);
    }
};

const fetchRecentDrives = async () => {
    try {
        const response = await api.get('/student/drives');
        recentDrives.value = response.data;
    } catch (error) {
        console.error('Error fetching recent drives:', error);
    }
};

const viewOrganisation = (companyId) => {
    router.push(`/student/organisation/${companyId}`);
};

const viewDrive = (driveId) => {
    router.push(`/student/drive/${driveId}`);
};

const fetchDashboard = async () => {
    isLoading.value = true;
    try {
        await Promise.all([fetchOrganisations(), fetchAppliedDrives(), fetchRecentDrives()]);
    } finally {
        isLoading.value = false;
    }
};

onMounted(() => {
    fetchDashboard();
});

</script>

<template>
    <div>
        <h1>Student Dashboard</h1>
        <button @click="logout">Logout</button>
        <router-link to="/Profile"><button>Profile</button></router-link>
        <!-- This button takes to a page where student can see their application history -->
        <router-link :to = "`/student/application-history`"><button>History</button></router-link>

        <h2>Recent Organisations</h2>
        <p>Browse the latest approved organisations and their open drives.</p>

        <p v-if="isLoading">Loading organisations and applications...</p>
        <p v-else-if="organisations.length === 0">No organisations available right now.</p>
        <ul v-else>
            <li v-for="organisation in organisations" :key="organisation.company_id">
                <div>
                    <strong>{{ organisation.company_name }}</strong>
                    <div>Ongoing drives: {{ organisation.ongoing_drives_count }} • Status: {{ organisation.status }}</div>
                    <div>{{ organisation.hr_contact }}<span v-if="organisation.website"> • {{ organisation.website }}</span></div>
                    <div v-if="organisation.email">{{ organisation.email }}</div>
                    <button @click="viewOrganisation(organisation.company_id)">View</button>
                </div>
            </li>
        </ul>

        <h2>Applied Drives</h2>
        <p>See the current status of every drive you have applied to.</p>

        <p v-if="!isLoading && appliedDrives.length === 0">You have not applied to any drives yet.</p>
        <ul v-else>
            <li v-for="application in appliedDrives" :key="application.application_id">
                <div>
                    <strong>{{ application.company_name }}</strong> -
                    <span>{{ application.drive_title }}</span> -
                    <span>Drive status: {{ application.drive_status }}</span> -
                    <span>Application status: {{ application.application_status }}</span> -
                    <span>Applied: {{ formatDate(application.applied_on) }}</span>
                    <span v-if="application.selected_at"> - Selected: {{ formatDate(application.selected_at) }}</span>
                    <button @click="viewDrive(application.drive_id)">View</button>
                </div>
            </li>
        </ul>

        <h2>Recent Drives</h2>
        <p>Browse the 5 most recent placement drives.</p>

        <p v-if="!isLoading && recentDrives.length === 0">No recent drives available right now.</p>
        <ul v-else>
            <li v-for="drive in recentDrives" :key="drive.drive_id">
                {{ drive.company_name }} - {{ drive.job_title }} - Status: {{ drive.status }} - Deadline: {{ formatDate(drive.application_deadline) }}
                <div v-if="drive.job_description">{{ drive.job_description }}</div>
                <div v-if="drive.eligibility_criteria">Eligibility: {{ drive.eligibility_criteria }}</div>
                <button @click="viewDrive(drive.drive_id)">View Details</button>
            </li>
        </ul>
    </div>
</template>