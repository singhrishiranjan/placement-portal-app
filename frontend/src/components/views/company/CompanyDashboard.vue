<script setup>

import { useRouter } from 'vue-router';
import { useAuthStore } from '@/stores/auth';
import { onMounted, ref } from 'vue';
import api from '@/api';

const router = useRouter()
const authStore = useAuthStore()



const company = ref(null);
const fetchCompanyDetails = async () => {    
    try {
        const response = await api.get(`/company/details`);
        company.value = response.data;
    } catch (error) {
        console.error('Error fetching company profile:', error);
    }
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
    <div class="dashboard-content p-4" v-if="company">
        

        <!-- Drives Content (Only visible if approved) -->
        <div class="row g-4" v-if="company.status === 'approved'">
            
            <!-- ===================== ONGOING DRIVES (INFO/CYAN THEME) ===================== -->
            <div class="col-12">
                <div class="card shadow bg-white border-0 border-start border-5 border-info">
                    <div class="card-header bg-info-subtle text-info-emphasis fw-bold border-bottom-0">
                        Ongoing Drives
                        <span class="badge bg-info text-dark float-end" v-if="ongoingDrives && ongoingDrives.length">{{ ongoingDrives.length }}</span>
                    </div>
                    <ul class="list-group list-group-flush" v-if="ongoingDrives && ongoingDrives.length">
                        <li class="list-group-item d-flex flex-column flex-md-row justify-content-between align-items-start py-3" v-for="drive in ongoingDrives" :key="drive.drive_id">
                            <div class="w-100 pe-md-3">
                                <div class="fw-bold text-dark fs-6 mb-1">
                                    {{ drive.job_title }}
                                </div>
                                <div class="text-secondary small mb-2 lh-sm">
                                    {{ drive.job_description }}
                                </div>
                                <div class="d-flex flex-wrap align-items-center gap-2 small text-secondary mb-2">
                                    <span class="badge bg-light text-dark border">Deadline: {{ drive.application_deadline }}</span>
                                    <span class="text-light-emphasis" v-if="drive.eligibility_criteria">•</span>
                                    <span v-if="drive.eligibility_criteria">Eligibility: <strong class="text-dark">{{ drive.eligibility_criteria }}</strong></span>
                                </div>
                                <div class="small d-flex flex-wrap align-items-center gap-2">
                                    <span class="badge bg-info-subtle text-info-emphasis border border-info-subtle text-capitalize">Status: {{ drive.status }}</span>
                                </div>
                            </div>
                            <div class="mt-3 mt-md-0 align-self-stretch align-self-md-center flex-shrink-0">
                                <router-link :to="`/company/drive/${drive.drive_id}`" class="d-grid d-md-block text-decoration-none">
                                    <button class="btn btn-outline-info text-dark btn-sm px-4">View</button>
                                </router-link>
                            </div>
                        </li>
                    </ul>
                    <div class="card-body text-muted small text-center" v-else>No ongoing drives.</div>
                </div>
            </div>

            <!-- ===================== PENDING DRIVES (INFO/CYAN THEME) ===================== -->
            <div class="col-12">
                <div class="card shadow bg-white border-0 border-start border-5 border-info">
                    <div class="card-header bg-info-subtle text-info-emphasis fw-bold border-bottom-0">
                        Pending Drives
                        <span class="badge bg-info text-dark float-end" v-if="pendingDrives && pendingDrives.length">{{ pendingDrives.length }}</span>
                    </div>
                    <ul class="list-group list-group-flush" v-if="pendingDrives && pendingDrives.length">
                        <li class="list-group-item d-flex flex-column flex-md-row justify-content-between align-items-start py-3" v-for="drive in pendingDrives" :key="drive.drive_id">
                            <div class="w-100 pe-md-3">
                                <div class="fw-bold text-dark fs-6 mb-1">
                                    {{ drive.job_title }}
                                </div>
                                <div class="text-secondary small mb-2 lh-sm">
                                    {{ drive.job_description }}
                                </div>
                                <div class="d-flex flex-wrap align-items-center gap-2 small text-secondary mb-2">
                                    <span class="badge bg-light text-dark border">Deadline: {{ drive.application_deadline }}</span>
                                    <span class="text-light-emphasis" v-if="drive.eligibility_criteria">•</span>
                                    <span v-if="drive.eligibility_criteria">Eligibility: <strong class="text-dark">{{ drive.eligibility_criteria }}</strong></span>
                                </div>
                                <div class="small d-flex flex-wrap align-items-center gap-2">
                                    <span class="badge bg-info-subtle text-info-emphasis border border-info-subtle text-capitalize">Status: {{ drive.status }}</span>
                                </div>
                            </div>
                            <div class="mt-3 mt-md-0 align-self-stretch align-self-md-center flex-shrink-0">
                                <router-link :to="`/company/drive/${drive.drive_id}`" class="d-grid d-md-block text-decoration-none">
                                    <button class="btn btn-outline-info text-dark btn-sm px-4">View</button>
                                </router-link>
                            </div>
                        </li>
                    </ul>
                    <div class="card-body text-muted small text-center" v-else>No pending drives.</div>
                </div>
            </div>

            <!-- ===================== COMPLETED DRIVES (INFO/CYAN THEME) ===================== -->
            <div class="col-12">
                <div class="card shadow bg-white border-0 border-start border-5 border-info">
                    <div class="card-header bg-info-subtle text-info-emphasis fw-bold border-bottom-0">
                        Completed Drives
                        <span class="badge bg-info text-dark float-end" v-if="completedDrives && completedDrives.length">{{ completedDrives.length }}</span>
                    </div>
                    <ul class="list-group list-group-flush" v-if="completedDrives && completedDrives.length">
                        <li class="list-group-item d-flex flex-column flex-md-row justify-content-between align-items-start py-3" v-for="drive in completedDrives" :key="drive.drive_id">
                            <div class="w-100 pe-md-3">
                                <div class="fw-bold text-dark fs-6 mb-1">
                                    {{ drive.job_title }}
                                </div>
                                <div class="text-secondary small mb-2 lh-sm">
                                    {{ drive.job_description }}
                                </div>
                                <div class="d-flex flex-wrap align-items-center gap-2 small text-secondary mb-2">
                                    <span class="badge bg-light text-dark border">Deadline: {{ drive.application_deadline }}</span>
                                    <span class="text-light-emphasis" v-if="drive.eligibility_criteria">•</span>
                                    <span v-if="drive.eligibility_criteria">Eligibility: <strong class="text-dark">{{ drive.eligibility_criteria }}</strong></span>
                                </div>
                                <div class="small d-flex flex-wrap align-items-center gap-2">
                                    <span class="badge bg-info-subtle text-info-emphasis border border-info-subtle text-capitalize">Status: {{ drive.status }}</span>
                                </div>
                            </div>
                            <div class="mt-3 mt-md-0 align-self-stretch align-self-md-center flex-shrink-0">
                                <router-link :to="`/company/drive/${drive.drive_id}`" class="d-grid d-md-block text-decoration-none">
                                    <button class="btn btn-outline-info text-dark btn-sm px-4">View</button>
                                </router-link>
                            </div>
                        </li>
                    </ul>
                    <div class="card-body text-muted small text-center" v-else>No completed drives.</div>
                </div>
            </div>

        </div>

        <!-- Pending Approval Notice -->
        <div class="row mt-4" v-else>
            <div class="col-12">
                <div class="alert alert-warning shadow-sm border-start border-5 border-warning d-flex align-items-center" role="alert">
                    <div>
                        <h5 class="alert-heading fw-bold mb-1">Account Pending Approval</h5>
                        <p class="mb-0 text-dark small">Your company profile is currently being reviewed by the administration. You will be able to manage drives once approved.</p>
                    </div>
                </div>
            </div>
        </div>

    </div>
</template>

<style scoped>
.dashboard-content {
    min-height: 100%;
}
</style>