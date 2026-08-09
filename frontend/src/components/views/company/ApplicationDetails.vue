<script setup>
import { onMounted, ref } from 'vue';
import api from '@/api';
import { useRoute } from 'vue-router';

const route = useRoute();
const application_id = route.query.application_id;
const drive_id = route.params.drive_id;
const application = ref(null);

const applicationFields = [
    { key: 'student_enrollment_no', label: 'Enrollment Number' },
    { key: 'student_full_name', label: 'Student Name' },
    { key: 'student_email', label: 'Student Email' },
    { key: 'student_department', label: 'Department' },
    { key: 'student_cgpa', label: 'CGPA' },
    { key: 'student_graduation_year', label: 'Graduation Year' },
    { key: 'status', label: 'Status' },
    { key: 'selected_at', label: 'Selected At' },
];

const displayValue = (value) => {
    if (value === null || value === undefined || value === '') {
        return 'Not set';
    }
    return value;
};

const getResumeDownloadUrl = () => {
    if (!application.value?.student_id || !application.value?.resume_file_path) {
        return '';
    }

    return `${api.defaults.baseURL}/files/resume/download/${application.value.student_id}`;
};

const getResumeFileName = () => {
    if (!application.value?.resume_file_path) {
        return 'Resume';
    }

    return application.value.resume_file_path.split('/').pop();
};

const hasResume = () => Boolean(application.value?.resume_file_path);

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

const getStatusBadgeClass = (status) => {
    if (!status) return 'bg-secondary';
    
    switch (status.toLowerCase()) {
        case 'selected':
            return 'bg-success text-white';
        case 'rejected':
            return 'bg-danger text-white';
        case 'shortlisted':
            return 'bg-info text-dark';
        case 'waiting':
            return 'bg-warning text-dark';
        case 'applied':
            return 'bg-primary text-white';
        default:
            return 'bg-secondary text-white';
    }
};

onMounted(() => {
    fetchApplicationDetails(application_id);
});
</script>

<template>
    <div class="dashboard-content p-4">
        
        <!-- Loading State -->
        <div v-if="!application" class="d-flex justify-content-center align-items-center py-5">
            <div class="spinner-border text-warning" role="status">
                <span class="visually-hidden">Loading...</span>
            </div>
        </div>

        <!-- Main Content -->
        <div v-else class="row g-4 max-w-4xl mx-auto">
            
            <div class="col-12">
                <div class="card shadow bg-white border-0 border-start border-5 border-warning">
                    
                    <!-- Header -->
                    <div class="card-header bg-warning-subtle text-warning-emphasis fw-bold border-bottom-0 d-flex flex-wrap justify-content-between align-items-center py-3">
                        <span class="fs-5">Application Details</span>
                        <span :class="['badge fs-6', getStatusBadgeClass(application.status)]">
                            {{ application.status ? application.status.toUpperCase() : 'UNKNOWN' }}
                        </span>
                    </div>

                    <div class="card-body p-4">

                        <!-- Resume Card -->
                        <div class="mb-4">
                            <h5 class="text-warning-emphasis mb-3">Resume</h5>
                            <div class="card bg-light border-0">
                                <div class="card-body p-3 d-flex align-items-center gap-3">
                                    <div v-if="hasResume()" class="d-flex flex-column">
                                        <a
                                            :href="getResumeDownloadUrl()"
                                            target="_blank"
                                            rel="noopener"
                                            class="d-flex align-items-center gap-3 text-decoration-none"
                                            :title="`Open or download ${getResumeFileName()}`"
                                        >
                                            <div class="bg-warning bg-opacity-10 text-warning rounded-circle d-flex align-items-center justify-content-center flex-shrink-0" style="width: 48px; height: 48px;">
                                                <span class="fs-4" aria-hidden="true">📄</span>
                                            </div>
                                            <div class="d-flex flex-column">
                                                <span class="fw-bold text-dark">{{ getResumeFileName() }}</span>
                                                <span class="text-muted small">Click to open or download</span>
                                            </div>
                                        </a>
                                    </div>
                                    <div v-else class="text-muted">
                                        No resume uploaded yet.
                                    </div>
                                </div>
                            </div>
                        </div>

                        <hr class="text-muted opacity-25">
                        
                        <!-- Application Information Grid -->
                        <div class="row row-cols-1 row-cols-md-2 g-4 mb-4">
                            <div v-for="field in applicationFields" :key="field.key" class="col">
                                <div class="text-muted small fw-semibold text-uppercase mb-1">{{ field.label }}</div>
                                <div class="fw-bold text-dark fs-6">{{ displayValue(application[field.key]) }}</div>
                            </div>
                        </div>

                        <hr class="text-muted opacity-25">

                        <!-- Resume Summary Section -->
                        <h5 class="text-warning-emphasis mb-3">Resume Summary</h5>
                        <div class="bg-light p-3 rounded mb-4">
                            <p class="text-dark mb-0">{{ displayValue(application.student_resume_summary) }}</p>
                        </div>

                        <hr class="text-muted opacity-25">

                        <!-- Application Status Update -->
                        <div class="mt-4">
                            <label for="status" class="form-label text-muted small fw-semibold text-uppercase mb-2">Update Application Status</label>
                            <div class="d-flex align-items-center gap-3">
                                <select 
                                    id="status" 
                                    class="form-select w-auto shadow-sm" 
                                    v-model="application.status" 
                                    @change="updateStatus(application.application_id, application.status)"
                                >
                                    <option value="applied">Applied</option>
                                    <option value="shortlisted">Shortlisted</option>
                                    <option value="rejected">Rejected</option>
                                    <option value="selected">Selected</option>
                                    <option value="waiting">Waiting</option>
                                </select>
                                
                                <button
                                    type="button"
                                    class="btn btn-outline-secondary shadow-sm"
                                    @click="resetStatus"
                                    :disabled="application.status === 'applied'"
                                >
                                    Reset
                                </button>
                            </div>
                        </div>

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
.max-w-4xl {
    max-width: 900px;
}
</style>