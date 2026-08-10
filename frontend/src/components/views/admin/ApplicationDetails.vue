<script setup>
import { ref, onMounted } from 'vue';
import { useRoute } from 'vue-router';
import api from '@/api';

const route = useRoute();
const applicationId = route.params.application_id;

const application = ref(null);
const student = ref(null);
const drive = ref(null);
const isLoading = ref(true);
const errorMessage = ref('');

const applicationFields = [
    { key: 'applied_on', label: 'Applied On' },
    { key: 'selected_at', label: 'Selected At' }
];

const studentFields = [
    { key: 'enrollment_no', label: 'Enrollment Number' },
    { key: 'username', label: 'Username' },
    { key: 'full_name', label: 'Full Name' },
    { key: 'department', label: 'Department' },
    { key: 'cgpa', label: 'CGPA' },
    { key: 'graduation_year', label: 'Graduation Year' },
    { key: 'resume_file_path', label: 'Resume File Path' },
    { key: 'status', label: 'Student Status' }
];

const driveFields = [
    { key: 'company_name', label: 'Company Name' },
    { key: 'job_title', label: 'Job Title' },
    { key: 'application_deadline', label: 'Application Deadline' },
    { key: 'job_description', label: 'Job Description' },
    { key: 'eligibility_criteria', label: 'Eligibility Criteria' },
    { key: 'status', label: 'Drive Status' }
];

const displayValue = (value) => {
    if (value === null || value === undefined || value === '') {
        return 'Not set';
    }
    return value;
};

const getResumeDownloadUrl = () => {
    if (!student.value?.student_id || !student.value?.resume_file_path) {
        return '';
    }

    return `${api.defaults.baseURL}/files/resume/download/${student.value.student_id}`;
};

const getResumeFileName = () => {
    if (!student.value?.resume_file_path) {
        return 'Resume';
    }

    return student.value.resume_file_path.split('/').pop();
};

const hasResume = () => Boolean(student.value?.resume_file_path);

const formatDateTime = (value) => {
    if (!value) {
        return 'Not set';
    }

    const date = new Date(value);
    return Number.isNaN(date.getTime()) ? value : date.toLocaleString();
};

const getDisplayValue = (field, source) => {
    if (!source) {
        return 'Not set';
    }

    if (['applied_on', 'selected_at', 'application_deadline'].includes(field)) {
        return formatDateTime(source[field]);
    }

    return displayValue(source[field]);
};

// Helper for status badge colors
const getStatusBadgeClass = (status) => {
    // Assuming standard application statuses (adjust if your backend uses different terms)
    switch (status?.toLowerCase()) {
        case 'selected': 
        case 'hired':
        case 'approved': 
            return 'bg-success';
        case 'pending': 
        case 'in_progress':
            return 'bg-warning text-dark';
        case 'rejected': 
            return 'bg-danger';
        default: 
            return 'bg-secondary';
    }
};

const loadRelatedDetails = async (applicationRecord) => {
    const requests = [];

    if (applicationRecord?.student_user_id) {
        requests.push(
            api.get(`/admin/students?user_id=${applicationRecord.student_user_id}`)
                .then((response) => {
                    student.value = response.data;
                })
                .catch((error) => {
                    console.error('Failed to fetch student details:', error);
                    student.value = null;
                })
        );
    }

    if (applicationRecord?.drive_id) {
        requests.push(
            api.get(`/admin/drives?drive_id=${applicationRecord.drive_id}`)
                .then((response) => {
                    drive.value = response.data;
                })
                .catch((error) => {
                    console.error('Failed to fetch drive details:', error);
                    drive.value = null;
                })
        );
    }

    await Promise.allSettled(requests);
};

onMounted(async () => {
    try {
        const response = await api.get(`/admin/applications?application_id=${applicationId}`);
        application.value = response.data;

        await loadRelatedDetails(application.value);
    } catch (error) {
        console.error('Failed to fetch application details:', error);
        errorMessage.value = error?.response?.data?.message || 'Failed to load application details.';
    } finally {
        isLoading.value = false;
    }
});
</script>

<template>
    <div class="dashboard-content p-4">
        
        <!-- Loading State -->
        <div v-if="isLoading" class="d-flex justify-content-center align-items-center py-5">
            <div class="spinner-border text-warning" role="status">
                <span class="visually-hidden">Loading...</span>
            </div>
        </div>

        <!-- Error State -->
        <div v-else-if="errorMessage" class="alert alert-danger mx-auto max-w-4xl" role="alert">
            {{ errorMessage }}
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
                        
                        <!-- Application Information Grid -->
                        <div class="row row-cols-1 row-cols-md-2 g-4 mb-4">
                            <div v-for="field in applicationFields" :key="field.key" class="col">
                                <div class="text-muted small fw-semibold text-uppercase mb-1">{{ field.label }}</div>
                                <div class="fw-bold text-dark fs-6">{{ getDisplayValue(field.key, application) }}</div>
                            </div>
                        </div>

                        <hr class="text-muted opacity-25 mb-4">

                        <!-- Student Details -->
                        <div class="mb-4">
                            <h5 class="text-warning-emphasis mb-3">Student Details</h5>
                            <div class="row row-cols-1 row-cols-md-2 g-4">
                                <div v-for="field in studentFields" :key="field.key" class="col">
                                    <div class="text-muted small fw-semibold text-uppercase mb-1">{{ field.label }}</div>
                                    <div class="fw-bold text-dark fs-6" style="white-space: pre-wrap;">
                                        {{ getDisplayValue(field.key, student) }}
                                    </div>
                                </div>
                            </div>
                        </div>

                        <hr class="text-muted opacity-25 mb-4">

                        <!-- Resume Section -->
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

                        <hr class="text-muted opacity-25 mb-4">

                        <!-- Job Details -->
                        <div>
                            <h5 class="text-warning-emphasis mb-3">Job Details</h5>
                            <div class="row row-cols-1 row-cols-md-2 g-4">
                                <div v-for="field in driveFields" :key="field.key" :class="['col', { 'col-md-12': ['job_description', 'eligibility_criteria'].includes(field.key) }]">
                                    <div class="text-muted small fw-semibold text-uppercase mb-1">{{ field.label }}</div>
                                    <div v-if="['job_description', 'eligibility_criteria'].includes(field.key)" class="text-dark fs-6" style="white-space: pre-wrap;">
                                        {{ getDisplayValue(field.key, drive) }}
                                    </div>
                                    <div v-else class="fw-bold text-dark fs-6">
                                        {{ getDisplayValue(field.key, drive) }}
                                    </div>
                                </div>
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