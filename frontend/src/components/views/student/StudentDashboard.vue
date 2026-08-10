<script setup>

import { useRouter } from 'vue-router';
import { useAuthStore } from '@/stores/auth';
import { onMounted, ref, computed } from 'vue';
import api from '@/api';

const router = useRouter();
const authStore = useAuthStore();
const organisations = ref([]);
const appliedDrives = ref([]);
const recentDrives = ref([]);
const studentProfile = ref(null);

const totalApplied = computed(() => appliedDrives.value.length);
const shortlistedCount = computed(() => {
    return appliedDrives.value.filter(a => {
        const status = (a.application_status || '').toString().toLowerCase();
        return status.includes('shortlist') || status === 'shortlisted';
    }).length;
});

const formatDate = (value) => {
    if (!value) return 'N/A';
    return new Date(value).toLocaleString();
};

const isStudentVerified = computed(() => {
    const status = (studentProfile.value?.status || '').toString().toLowerCase();
    return status === 'verified' || status === 'approved';
});

const fetchStudentProfile = async () => {
    try {
        const response = await api.get('/student/details');
        studentProfile.value = response.data;
    } catch (error) {
        console.error('Error fetching student profile:', error);
    }
};

const fetchOrganisations = async () => {
    try {
        const response = await api.get('/student/organisations');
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
        console.error('Error fetching applications:', error);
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

onMounted(() => {
    fetchStudentProfile();
    Promise.all([fetchOrganisations(), fetchAppliedDrives(), fetchRecentDrives()]);
});

</script>

<template>
    <div class="dashboard-content p-4">
        <div v-if="studentProfile === null" class="d-flex justify-content-center align-items-center py-5">
            <div class="spinner-border text-primary" role="status">
                <span class="visually-hidden">Loading...</span>
            </div>
        </div>

        <div v-else-if="isStudentVerified" class="row g-4">
            
            <!-- ===================== APPLIED DRIVES (PRIMARY/BLUE THEME) ===================== -->
            <div class="col-12">
                <div class="card shadow bg-white border-0 border-start border-5 border-info">
                    <div class="card-header bg-info-subtle text-info-emphasis fw-bold border-bottom-0 d-flex justify-content-between align-items-center flex-wrap">
                        <div>Applied Drives</div>
                        <div class="d-flex gap-2 align-items-center">
                            <span class="badge bg-primary" v-if="totalApplied">Applied: {{ totalApplied }}</span>
                            <span class="badge bg-success" v-if="shortlistedCount">Shortlisted: {{ shortlistedCount }}</span>
                        </div>
                    </div>
                    <ul class="list-group list-group-flush" v-if="appliedDrives.length">
                        <li class="list-group-item d-flex flex-column flex-md-row justify-content-between align-items-start py-3" v-for="application in appliedDrives" :key="application.application_id">
                            <div class="w-100 pe-md-3">
                                <div class="fw-bold text-dark fs-6 mb-1">
                                    {{ application.drive_title }}
                                    <span class="text-muted fw-normal small">at {{ application.company_name }}</span>
                                </div>
                                <div class="d-flex flex-wrap align-items-center gap-2 small text-secondary mb-2">
                                    <span class="badge bg-light text-dark border">Applied: {{ formatDate(application.applied_on) }}</span>
                                    <span v-if="application.selected_at" class="text-light-emphasis">•</span>
                                    <span v-if="application.selected_at" class="badge bg-light text-dark border">Selected: {{ formatDate(application.selected_at) }}</span>
                                </div>
                                <div class="small d-flex flex-wrap align-items-center gap-2">
                                    <span class="badge bg-info-subtle text-info-emphasis border border-info-subtle">App Status: {{ application.application_status }}</span>
                                    <span class="badge bg-info-subtle text-info-emphasis border border-info-subtle">Drive Status: {{ application.drive_status }}</span>
                                </div>
                            </div>
                            <div class="mt-3 mt-md-0 align-self-stretch align-self-md-center flex-shrink-0">
                                <div class="d-grid d-md-block text-decoration-none">
                                    <button @click="viewDrive(application.drive_id)" class="btn btn-outline-info text-dark btn-sm px-4">View Details</button>
                                </div>
                            </div>
                        </li>
                    </ul>
                    <div class="card-body text-muted small text-center" v-else>
                        You have not applied to any drives yet.
                    </div>
                </div>
            </div>

            <!-- ===================== RECENT DRIVES (INFO/CYAN THEME) ===================== -->
            <div class="col-12">
                <div class="card shadow bg-white border-0 border-start border-5 border-info">
                    <div class="card-header bg-info-subtle text-info-emphasis fw-bold border-bottom-0">
                        Recent Drives
                    </div>
                    <ul class="list-group list-group-flush" v-if="recentDrives.length">
                        <li class="list-group-item d-flex flex-column flex-md-row justify-content-between align-items-start py-3" v-for="drive in recentDrives" :key="drive.drive_id">
                            <div class="w-100 pe-md-3">
                                <div class="fw-bold text-dark fs-6 mb-1">
                                    {{ drive.job_title }}
                                    <span class="text-muted fw-normal small">at {{ drive.company_name }}</span>
                                </div>
                                
                                <div class="d-flex flex-column gap-1 small text-secondary mb-2" v-if="drive.job_description || drive.eligibility_criteria">
                                    <span v-if="drive.job_description" class="text-truncate d-inline-block" style="max-width: 100%;"><strong>Desc:</strong> {{ drive.job_description }}</span>
                                    <span v-if="drive.eligibility_criteria"><strong>Eligibility:</strong> {{ drive.eligibility_criteria }}</span>
                                </div>

                                <div class="d-flex flex-wrap align-items-center gap-2 small text-secondary mb-2">
                                    <span class="badge bg-light text-dark border">Deadline: {{ formatDate(drive.application_deadline) }}</span>
                                </div>
                                <div class="small d-flex flex-wrap align-items-center gap-2">
                                    <span class="badge bg-info-subtle text-info-emphasis border border-info-subtle">Status: {{ drive.status }}</span>
                                </div>
                            </div>
                            <div class="mt-3 mt-md-0 align-self-stretch align-self-md-center flex-shrink-0">
                                <div class="d-grid d-md-block text-decoration-none">
                                    <button @click="viewDrive(drive.drive_id)" class="btn btn-outline-info text-dark btn-sm px-4">View Details</button>
                                </div>
                            </div>
                        </li>
                    </ul>
                    <div class="card-body text-muted small text-center" v-else>
                        No recent drives available right now.
                    </div>
                </div>
            </div>

            <!-- ===================== RECENT ORGANISATIONS (SUCCESS/GREEN THEME) ===================== -->
            <div class="col-12">
                <div class="card shadow bg-white border-0 border-start border-5 border-success">
                    <div class="card-header bg-success-subtle text-success-emphasis fw-bold border-bottom-0">
                        Recent Organisations
                    </div>
                    <ul class="list-group list-group-flush" v-if="organisations.length">
                        <li class="list-group-item d-flex flex-column flex-md-row justify-content-between align-items-start py-3" v-for="organisation in organisations" :key="organisation.company_id">
                            <div class="w-100 pe-md-3">
                                <div class="fw-bold text-dark fs-6 mb-1">
                                    {{ organisation.company_name }}
                                </div>
                                <div class="d-flex flex-wrap align-items-center gap-2 small text-secondary mb-2">
                                    <span v-if="organisation.hr_contact" class="badge bg-light text-dark border">HR: {{ organisation.hr_contact }}</span>
                                    <span v-if="organisation.email && organisation.hr_contact" class="text-light-emphasis">•</span>
                                    <span v-if="organisation.email"><i class="bi bi-envelope"></i> {{ organisation.email }}</span>
                                    <span v-if="organisation.website" class="text-light-emphasis">•</span>
                                    <a v-if="organisation.website" :href="organisation.website" target="_blank" class="text-decoration-none">{{ organisation.website }}</a>
                                </div>
                                <div class="small d-flex flex-wrap align-items-center gap-2">
                                    <span class="badge bg-success-subtle text-success border border-success-subtle">Ongoing Drives: {{ organisation.ongoing_drives_count }}</span>
                                </div>
                            </div>
                            <div class="mt-3 mt-md-0 align-self-stretch align-self-md-center flex-shrink-0">
                                <div class="d-grid d-md-block text-decoration-none">
                                    <button @click="viewOrganisation(organisation.company_id)" class="btn btn-outline-success btn-sm px-4">View Organisation</button>
                                </div>
                            </div>
                        </li>
                    </ul>
                    <div class="card-body text-muted small text-center" v-else>
                        No organisations available right now.
                    </div>
                    

                </div>
            </div>

        </div>

        <div class="row mt-4" v-else>
            <div class="col-12">
                <div class="alert alert-warning shadow-sm border-start border-5 border-warning d-flex align-items-center" role="alert">
                    <div>
                        <h5 class="alert-heading fw-bold mb-1">Account Pending Verification</h5>
                        <p class="mb-0 text-dark small">Your student profile is currently being reviewed by the administration. You will be able to access dashboard features once verified.</p>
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
```eof

