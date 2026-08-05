<script setup>
import { onMounted, ref } from 'vue';
import api from '@/api';

const registeredStudents = ref([]);
const fetchRegisteredStudents = async () => {
    try {
        const response = await api.get('/admin/students?status=verified');
        registeredStudents.value = response.data.results;
    } catch (error) {
        console.error('Failed to fetch registered students:', error);
    }
}

const registeredCompanies = ref([]);
const fetchRegisteredCompanies = async () => {
    try {
        const response = await api.get('/admin/companies?status=approved');
        registeredCompanies.value = response.data.results;
    } catch (error) {
        console.error('Failed to fetch registered companies:', error);
    }
}

const unverifiedStudents = ref([]);
const fetchUnverifiedStudents = async () => {
    try {
        const response = await api.get('/admin/students?status=pending');
        unverifiedStudents.value = response.data.results;
    } catch (error) {
        console.error('Failed to fetch unverified students:', error);
    }
}

const unapprovedCompanies = ref([]);
const fetchUnapprovedCompanies = async () => {
    try {
        const response = await api.get('/admin/companies?status=pending');
        unapprovedCompanies.value = response.data.results;
    } catch (error) {
        console.error('Failed to fetch unapproved companies:', error);
    }
}

const ongoingDrives = ref([]);
const fetchOngoingDrives = async () => {
    try {
        const response = await api.get('/admin/drives?status=ongoing');
        ongoingDrives.value = response.data.results;
    } catch (error) {
        console.error('Failed to fetch ongoing drives:', error);
    }
}

const pendingDrives = ref([]);
const fetchPendingDrives = async () => {
    try {
        const response = await api.get('/admin/drives?status=pending');
        pendingDrives.value = response.data.results;
    } catch (error) {
        console.error('Failed to fetch pending drives:', error);
    }
}

const pendingApplications = ref([]);
const fetchPendingApplications = async () => {
    try {
        const response = await api.get('/admin/applications?status=applied');
        pendingApplications.value = response.data.results;
    } catch (error) {
        console.error('Failed to fetch pending applications:', error);
    }
}

onMounted(() => {
    fetchRegisteredStudents();
    fetchRegisteredCompanies();
    fetchUnverifiedStudents();
    fetchUnapprovedCompanies();
    fetchOngoingDrives();
    fetchPendingDrives();
    fetchPendingApplications();
});
</script>

<template>
    <div class="dashboard-content p-4">
        <div class="row g-4">
            
            <!-- ===================== STUDENTS (BLUE THEME) ===================== -->
            
            <!-- Registered Students Card -->
            <div class="col-12">
                <div class="card shadow bg-white border-0 border-start border-5 border-primary">
                    <div class="card-header bg-primary-subtle text-primary-emphasis fw-bold border-bottom-0">
                        Registered Students
                    </div>
                    <ul class="list-group list-group-flush" v-if="registeredStudents.length">
                        <li class="list-group-item d-flex flex-column flex-md-row justify-content-between align-items-start py-3" v-for="student in registeredStudents" :key="student.user_id">
                            <div class="w-100 pe-md-3">
                                <div class="fw-bold text-dark fs-6 mb-1">
                                    {{ student.full_name }} 
                                    <span class="text-muted fw-normal small">(@{{ student.username }})</span>
                                </div>
                                <div class="d-flex flex-wrap align-items-center gap-2 small text-secondary mb-2">
                                    <span class="badge bg-light text-dark border">ID: {{ student.enrollment_no }}</span>
                                    <span>{{ student.department }}</span>
                                    <span class="text-light-emphasis">•</span>
                                    <span>CGPA: <strong class="text-dark">{{ student.cgpa ?? 'N/A' }}</strong></span>
                                    <span class="text-light-emphasis">•</span>
                                    <span>Grad: <strong class="text-dark">{{ student.graduation_year ?? 'N/A' }}</strong></span>
                                </div>
                                <div class="small d-flex flex-wrap align-items-center gap-2">
                                    <span class="badge bg-primary-subtle text-primary border border-primary-subtle">Status: {{ student.status }}</span>
                                    <span v-if="student.admin_remarks" class="text-muted fst-italic">Remarks: {{ student.admin_remarks }}</span>
                                </div>
                            </div>
                            <div class="mt-3 mt-md-0 align-self-stretch align-self-md-center flex-shrink-0">
                                <router-link :to="`/admin/StudentProfile/${student.user_id}`" class="d-grid d-md-block text-decoration-none">
                                    <button class="btn btn-outline-primary btn-sm px-4">View</button>
                                </router-link>
                            </div>
                        </li>
                    </ul>
                    <div class="card-body text-muted small text-center" v-else>No registered students found.</div>
                </div>
            </div>

            <!-- Student Applications (Pending) Card -->
            <div class="col-12">
                <div class="card shadow bg-white border-0 border-start border-5 border-primary">
                    <div class="card-header bg-primary-subtle text-primary-emphasis fw-bold border-bottom-0">
                        Pending Student Verification
                        <span class="badge bg-primary float-end">{{ unverifiedStudents.length }}</span>
                    </div>
                    <ul class="list-group list-group-flush" v-if="unverifiedStudents.length">
                        <li class="list-group-item d-flex flex-column flex-md-row justify-content-between align-items-start py-3" v-for="student in unverifiedStudents" :key="student.user_id">
                            <div class="w-100 pe-md-3">
                                <div class="fw-bold text-dark fs-6 mb-1">
                                    {{ student.full_name }} 
                                    <span class="text-muted fw-normal small">(@{{ student.username }})</span>
                                </div>
                                <div class="d-flex flex-wrap align-items-center gap-2 small text-secondary mb-2">
                                    <span class="badge bg-light text-dark border">ID: {{ student.enrollment_no }}</span>
                                    <span>{{ student.department }}</span>
                                    <span class="text-light-emphasis">•</span>
                                    <span>CGPA: <strong class="text-dark">{{ student.cgpa ?? 'N/A' }}</strong></span>
                                    <span class="text-light-emphasis">•</span>
                                    <span>Grad: <strong class="text-dark">{{ student.graduation_year ?? 'N/A' }}</strong></span>
                                </div>
                                <div class="small d-flex flex-wrap align-items-center gap-2">
                                    <span class="badge bg-warning-subtle text-warning-emphasis border border-warning-subtle">Status: {{ student.status }}</span>
                                    <span v-if="student.admin_remarks" class="text-muted fst-italic">Remarks: {{ student.admin_remarks }}</span>
                                </div>
                            </div>
                            <div class="mt-3 mt-md-0 align-self-stretch align-self-md-center flex-shrink-0">
                                <router-link :to="`/admin/StudentProfile/${student.user_id}`" class="d-grid d-md-block text-decoration-none">
                                    <button class="btn btn-primary btn-sm px-4">Verify</button>
                                </router-link>
                            </div>
                        </li>
                    </ul>
                    <div class="card-body text-muted small text-center" v-else>No pending applications.</div>
                </div>
            </div>

            <!-- ===================== COMPANIES (GREEN THEME) ===================== -->

            <!-- Registered Companies Card -->
            <div class="col-12">
                <div class="card shadow bg-white border-0 border-start border-5 border-success">
                    <div class="card-header bg-success-subtle text-success-emphasis fw-bold border-bottom-0">
                        Registered Companies
                    </div>
                    <ul class="list-group list-group-flush" v-if="registeredCompanies.length">
                        <li class="list-group-item d-flex flex-column flex-md-row justify-content-between align-items-start py-3" v-for="company in registeredCompanies" :key="company.user_id">
                            <div class="w-100 pe-md-3">
                                <div class="fw-bold text-dark fs-6 mb-1">
                                    {{ company.company_name }} 
                                    <span class="text-muted fw-normal small">(@{{ company.username }})</span>
                                </div>
                                <div class="d-flex flex-wrap align-items-center gap-2 small text-secondary mb-2">
                                    <span class="badge bg-light text-dark border">HR: {{ company.hr_contact }}</span>
                                    <span v-if="company.website" class="text-light-emphasis">•</span>
                                    <a v-if="company.website" :href="company.website" target="_blank" class="text-decoration-none">{{ company.website }}</a>
                                </div>
                                <div class="small d-flex flex-wrap align-items-center gap-2">
                                    <span class="badge bg-success-subtle text-success border border-success-subtle">Status: {{ company.status }}</span>
                                    <span v-if="company.admin_remarks" class="text-muted fst-italic">Remarks: {{ company.admin_remarks }}</span>
                                </div>
                            </div>
                            <div class="mt-3 mt-md-0 align-self-stretch align-self-md-center flex-shrink-0">
                                <router-link :to="`/admin/CompanyProfile/${company.user_id}`" class="d-grid d-md-block text-decoration-none">
                                    <button class="btn btn-outline-success btn-sm px-4">View</button>
                                </router-link>
                            </div>
                        </li>
                    </ul>
                    <div class="card-body text-muted small text-center" v-else>No registered companies found.</div>
                </div>
            </div>

            <!-- Company Applications (Pending) Card -->
            <div class="col-12">
                <div class="card shadow bg-white border-0 border-start border-5 border-success">
                    <div class="card-header bg-success-subtle text-success-emphasis fw-bold border-bottom-0">
                        Pending Company Approvals
                        <span class="badge bg-success float-end">{{ unapprovedCompanies.length }}</span>
                    </div>
                    <ul class="list-group list-group-flush" v-if="unapprovedCompanies.length">
                        <li class="list-group-item d-flex flex-column flex-md-row justify-content-between align-items-start py-3" v-for="company in unapprovedCompanies" :key="company.user_id">
                            <div class="w-100 pe-md-3">
                                <div class="fw-bold text-dark fs-6 mb-1">
                                    {{ company.company_name }} 
                                    <span class="text-muted fw-normal small">(@{{ company.username }})</span>
                                </div>
                                <div class="d-flex flex-wrap align-items-center gap-2 small text-secondary mb-2">
                                    <span class="badge bg-light text-dark border">HR: {{ company.hr_contact }}</span>
                                    <span v-if="company.website" class="text-light-emphasis">•</span>
                                    <a v-if="company.website" :href="company.website" target="_blank" class="text-decoration-none">{{ company.website }}</a>
                                </div>
                                <div class="small d-flex flex-wrap align-items-center gap-2">
                                    <span class="badge bg-warning-subtle text-warning-emphasis border border-warning-subtle">Status: {{ company.status }}</span>
                                    <span v-if="company.admin_remarks" class="text-muted fst-italic">Remarks: {{ company.admin_remarks }}</span>
                                </div>
                            </div>
                            <div class="mt-3 mt-md-0 align-self-stretch align-self-md-center flex-shrink-0">
                                <router-link :to="`/admin/CompanyProfile/${company.user_id}`" class="d-grid d-md-block text-decoration-none">
                                    <button class="btn btn-success btn-sm px-4">Approve</button>
                                </router-link>
                            </div>
                        </li>
                    </ul>
                    <div class="card-body text-muted small text-center" v-else>No pending company apps.</div>
                </div>
            </div>

            <!-- ===================== DRIVES (INFO/CYAN THEME) ===================== -->

            <!-- Ongoing Drives Card -->
            <div class="col-12">
                <div class="card shadow bg-white border-0 border-start border-5 border-info">
                    <div class="card-header bg-info-subtle text-info-emphasis fw-bold border-bottom-0">
                        Ongoing Drives
                    </div>
                    <ul class="list-group list-group-flush" v-if="ongoingDrives.length">
                        <li class="list-group-item d-flex flex-column flex-md-row justify-content-between align-items-start py-3" v-for="drive in ongoingDrives" :key="drive.drive_id">
                            <div class="w-100 pe-md-3">
                                <div class="fw-bold text-dark fs-6 mb-1">
                                    {{ drive.job_title }} 
                                    <span class="text-muted fw-normal small">at {{ drive.company_name }}</span>
                                </div>
                                <div class="d-flex flex-wrap align-items-center gap-2 small text-secondary mb-2">
                                    <span class="badge bg-light text-dark border">Deadline: {{ drive.application_deadline }}</span>
                                </div>
                                <div class="small d-flex flex-wrap align-items-center gap-2">
                                    <span class="badge bg-info-subtle text-info-emphasis border border-info-subtle">Status: {{ drive.status }}</span>
                                </div>
                            </div>
                            <div class="mt-3 mt-md-0 align-self-stretch align-self-md-center flex-shrink-0">
                                <router-link :to="`/admin/DriveProfile/${drive.drive_id}`" class="d-grid d-md-block text-decoration-none">
                                    <button class="btn btn-outline-info text-dark btn-sm px-4">View</button>
                                </router-link>
                            </div>
                        </li>
                    </ul>
                    <div class="card-body text-muted small text-center" v-else>No ongoing drives.</div>
                </div>
            </div>

            <!-- Pending Drives Card -->
            <div class="col-12">
                <div class="card shadow bg-white border-0 border-start border-5 border-info">
                    <div class="card-header bg-info-subtle text-info-emphasis fw-bold border-bottom-0">
                        Pending Drives
                        <span class="badge bg-info text-dark float-end">{{ pendingDrives.length }}</span>
                    </div>
                    <ul class="list-group list-group-flush" v-if="pendingDrives.length">
                        <li class="list-group-item d-flex flex-column flex-md-row justify-content-between align-items-start py-3" v-for="drive in pendingDrives" :key="drive.drive_id">
                            <div class="w-100 pe-md-3">
                                <div class="fw-bold text-dark fs-6 mb-1">
                                    {{ drive.job_title }} 
                                    <span class="text-muted fw-normal small">at {{ drive.company_name }}</span>
                                </div>
                                <div class="d-flex flex-wrap align-items-center gap-2 small text-secondary mb-2">
                                    <span class="badge bg-light text-dark border">Deadline: {{ drive.application_deadline }}</span>
                                </div>
                                <div class="small d-flex flex-wrap align-items-center gap-2">
                                    <span class="badge bg-warning-subtle text-warning-emphasis border border-warning-subtle">Status: {{ drive.status }}</span>
                                </div>
                            </div>
                            <div class="mt-3 mt-md-0 align-self-stretch align-self-md-center flex-shrink-0">
                                <router-link :to="`/admin/DriveProfile/${drive.drive_id}`" class="d-grid d-md-block text-decoration-none">
                                    <button class="btn btn-info text-dark btn-sm px-4">View</button>
                                </router-link>
                            </div>
                        </li>
                    </ul>
                    <div class="card-body text-muted small text-center" v-else>No pending drives.</div>
                </div>
            </div>

            <!-- ===================== APPLICATIONS (WARNING/YELLOW THEME) ===================== -->

            <!-- Pending Applications Card -->
            <div class="col-12">
                <div class="card shadow bg-white border-0 border-start border-5 border-warning">
                    <div class="card-header bg-warning-subtle text-warning-emphasis fw-bold border-bottom-0">
                        Pending Job Applications
                        <span class="badge bg-warning text-dark float-end">{{ pendingApplications.length }}</span>
                    </div>
                    <ul class="list-group list-group-flush" v-if="pendingApplications.length">
                        <li class="list-group-item d-flex flex-column flex-md-row justify-content-between align-items-start py-3" v-for="application in pendingApplications" :key="application.application_id">
                            <div class="w-100 pe-md-3">
                                <div class="fw-bold text-dark fs-6 mb-1">
                                    Application #{{ application.application_id }}
                                </div>
                                <div class="d-flex flex-wrap align-items-center gap-2 small text-secondary mb-2">
                                    <span class="badge bg-light text-dark border">Student ID: {{ application.student_user_id }}</span>
                                    <span class="badge bg-light text-dark border">Drive ID: {{ application.drive_id }}</span>
                                    <span v-if="application.applied_on" class="text-light-emphasis">•</span>
                                    <span v-if="application.applied_on">Applied: <strong class="text-dark">{{ application.applied_on }}</strong></span>
                                    <span v-if="application.selected_at" class="text-light-emphasis">•</span>
                                    <span v-if="application.selected_at">Selected: <strong class="text-dark">{{ application.selected_at }}</strong></span>
                                </div>
                                <div class="small d-flex flex-wrap align-items-center gap-2">
                                    <span class="badge bg-warning-subtle text-warning-emphasis border border-warning-subtle">Status: {{ application.status }}</span>
                                </div>
                            </div>
                            <div class="mt-3 mt-md-0 align-self-stretch align-self-md-center flex-shrink-0">
                                <router-link :to="`/admin/ApplicationProfile/${application.application_id}`" class="d-grid d-md-block text-decoration-none">
                                    <button class="btn btn-outline-warning text-dark btn-sm px-4">View</button>
                                </router-link>
                            </div>
                        </li>
                    </ul>
                    <div class="card-body text-muted small text-center" v-else>No pending applications.</div>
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