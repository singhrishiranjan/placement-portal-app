<script setup>

import { useRouter } from 'vue-router';
import { useAuthStore } from '@/stores/auth';
import { onMounted, ref } from 'vue';
import api from '@/api';

const router = useRouter()
const authStore = useAuthStore()
const logout = async () => {
    try {
        await authStore.logout();
        router.replace('/login');
    } catch (error) {
        console.error('Logout failed:', error);
    }
};


const company = ref(null);
const fetchCompanyDetails = async () => {    
    try {
        const response = await api.get(`/company/details`);
        company.value = response.data;
    } catch (error) {
        console.error('Error fetching company profile:', error);
    }
};

const createDrive = () => {
    router.push('/company/createDrive');
};
    
const ongoingDrives = ref([]);
const fetchOngoingDrives = async () => {
    try {
        const response = await api.get(`/company/drives?status=ongoing`);
        ongoingDrives.value = response.data;
    } catch (error) {
        console.error('Error fetching ongoing drives:', error);
    }
};

const pendingDrives = ref([]);
const fetchPendingDrives = async () => {
    try {
        const response = await api.get(`/company/drives?status=pending`);
        pendingDrives.value = response.data;
    } catch (error) {
        console.error('Error fetching pending drives:', error);
    }
};

const completedDrives = ref([]);
const fetchCompletedDrives = async () => {
    try {
        const response = await api.get(`/company/drives?status=completed`);
        completedDrives.value = response.data;
    } catch (error) {
        console.error('Error fetching ongoing drives:', error);
    }
};

onMounted(() => {
    fetchCompanyDetails();
    fetchOngoingDrives();
    fetchPendingDrives();
    fetchCompletedDrives();

});

</script>

<template>
    <div v-if="company">
        <div>
            <h1>Company Dashboard</h1>
        </div>
        <div>
            <button @click="logout">Logout</button>
        </div>
    
        <div>
            <router-link :to="`/Profile`"><button>Profile</button></router-link>
        </div>
    
        <div>
            <button 
            :disabled="company.status != 'approved'"
            @click="createDrive">
            Create Drive
            </button>
        </div>
    </div>

    <!-- This is to see ongoing drives by company -->
     <div>
        <h3>Ongoing Drives</h3>
        <div v-if="company && company.status === 'approved'">
            <ol>
                <li v-for="drive in ongoingDrives" :key="drive.drive_id">
                    <div>
                        <strong>{{ drive.job_title }}</strong>
                        <div>{{ drive.job_description }}</div>
                        <div>Deadline: {{ drive.application_deadline }} • Status: {{ drive.status }}</div>
                        <div v-if="drive.eligibility_criteria">Eligibility: {{ drive.eligibility_criteria }}</div>
                        <router-link :to="`/company/drive/${drive.drive_id}`"><button>View</button></router-link>
                    </div>
                </li>
            </ol>
        </div>
     </div>

    <div>
        <h3>Pending Drives</h3>
        <div v-if="company && company.status === 'approved'">
            <ol>
                <li v-for="drive in pendingDrives" :key="drive.drive_id">
                    <div>
                        <strong>{{ drive.job_title }}</strong>
                        <div>{{ drive.job_description }}</div>
                        <div>Deadline: {{ drive.application_deadline }} • Status: {{ drive.status }}</div>
                        <div v-if="drive.eligibility_criteria">Eligibility: {{ drive.eligibility_criteria }}</div>
                        <router-link :to="`/company/drive/${drive.drive_id}`"><button>View</button></router-link>
                    </div>
                </li>
            </ol>
        </div>
    </div>

    <div>
        <h3>Completed Drives</h3>
        <div v-if="company && company.status === 'approved'">
            <ol>
                <li v-for="drive in completedDrives" :key="drive.drive_id">
                    <div>
                        <strong>{{ drive.job_title }}</strong>
                        <div>{{ drive.job_description }}</div>
                        <div>Deadline: {{ drive.application_deadline }} • Status: {{ drive.status }}</div>
                        <div v-if="drive.eligibility_criteria">Eligibility: {{ drive.eligibility_criteria }}</div>
                        <router-link :to="`/company/drive/${drive.drive_id}`"><button>View</button></router-link>
                    </div>
                </li>
            </ol>
        </div>      
    </div>

</template>
