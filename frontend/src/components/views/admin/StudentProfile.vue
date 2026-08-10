<script setup>
import { ref, onMounted } from 'vue';
import { useRoute } from 'vue-router';
import api from '@/api';

const route = useRoute();
const studentUserId = route.params.user_id;
const student = ref(null);

const adminRemarks = ref('');
const isUpdating = ref(false);

const studentFields = [
    { key: 'enrollment_no', label: 'Enrollment Number' },
    { key: 'username', label: 'Username' },
    { key: 'full_name', label: 'Full Name' },
    { key: 'email', label: 'Email' },
    { key: 'department', label: 'Department' },
    { key: 'cgpa', label: 'CGPA' },
    { key: 'graduation_year', label: 'Graduation Year' },
    { key: 'resume_file_path', label: 'Resume File Path' },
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

// Helper for status badge colors
const getStatusBadgeClass = (status) => {
    switch (status) {
        case 'verified': return 'bg-success';
        case 'pending': return 'bg-warning text-dark';
        case 'revision_requested': return 'bg-info text-dark';
        case 'blacklisted': return 'bg-danger';
        default: return 'bg-secondary';
    }
};

onMounted(async () => {
    try {
        const response = await api.get(`/admin/students?user_id=${studentUserId}`);
        student.value = response.data;
        adminRemarks.value = student.value.admin_remarks || '';
    } catch (error) {
        console.error('Failed to fetch student profile:', error);
    }
});

const updateStatus = async (newStatus) => {
    isUpdating.value = true;
    try {
        await api.put(`/admin/studentProfile/${studentUserId}/status`, {
            status: newStatus,
            admin_remarks: adminRemarks.value
        });

        student.value.status = newStatus;
        student.value.admin_remarks = adminRemarks.value;

        // alert(`Status successfully updated to: ${newStatus}`);
    } catch (error) {
        console.error('Failed to update status:', error);
        alert('An error occurred while updating the status.');
    } finally {
        isUpdating.value = false;
    }
};
</script>

<template>
    <div class="dashboard-content p-4">
        
        <!-- Loading State -->
        <div v-if="!student" class="d-flex justify-content-center align-items-center py-5">
            <div class="spinner-border text-primary" role="status">
                <span class="visually-hidden">Loading...</span>
            </div>
        </div>

        <!-- Main Content -->
        <div v-else class="row g-4 max-w-4xl mx-auto">
            
            <div class="col-12">
                <div class="card shadow bg-white border-0 border-start border-5 border-primary">
                    
                    <!-- Header -->
                    <div class="card-header bg-primary-subtle text-primary-emphasis fw-bold border-bottom-0 d-flex flex-wrap justify-content-between align-items-center py-3">
                        <span class="fs-5">Student Profile</span>
                        <span :class="['badge fs-6', getStatusBadgeClass(student.status)]">
                            {{ student.status.toUpperCase() }}
                        </span>
                    </div>

                    <div class="card-body p-4">
                        
                        <!-- Student Information Grid -->
                        <div class="row row-cols-1 row-cols-md-2 g-4 mb-5">
                            <div v-for="field in studentFields" :key="field.key" class="col">
                                <div class="text-muted small fw-semibold text-uppercase mb-1">{{ field.label }}</div>
                                <div class="fw-bold text-dark fs-6">{{ displayValue(student[field.key]) }}</div>
                            </div>
                        </div>

                        <hr class="text-muted mb-4">

                        <!-- Resume Section -->
                        <h5 class="text-primary-emphasis mb-3">Resume</h5>
                        <div class="card bg-light border-0 mb-4">
                            <div class="card-body p-3 d-flex align-items-center gap-3">
                                <div v-if="hasResume()" class="d-flex flex-column">
                                    <a
                                        :href="getResumeDownloadUrl()"
                                        target="_blank"
                                        rel="noopener"
                                        class="d-flex align-items-center gap-3 text-decoration-none"
                                        :title="`Open or download ${getResumeFileName()}`"
                                    >
                                        <div class="bg-primary bg-opacity-10 text-primary rounded-circle d-flex align-items-center justify-content-center flex-shrink-0" style="width: 48px; height: 48px;">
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

                        <hr class="text-muted mb-4">

                        <!-- Resume Summary Section -->
                        <h5 class="text-primary-emphasis mb-3">Resume Summary</h5>
                        <div class="bg-light p-3 rounded mb-4">
                            <p class="text-dark mb-0">{{ displayValue(student.resume_summary) }}</p>
                        </div>

                        <hr class="text-muted mb-4">

                        <!-- Admin Actions Section -->
                        <h5 class="text-primary-emphasis mb-3">Admin Actions</h5>
                        
                        <div class="mb-4">
                            <label for="remarks" class="form-label text-muted small fw-semibold text-uppercase">Admin Remarks</label>
                            <textarea 
                                id="remarks" 
                                class="form-control" 
                                v-model="adminRemarks" 
                                rows="3" 
                                placeholder="Enter remarks for revision or blacklisting..."
                            ></textarea>
                        </div>

                        <!-- Action Buttons -->
                        <div class="d-flex flex-column flex-md-row gap-3">
                            <button
                                class="btn btn-success px-4"
                                :disabled="isUpdating || student.status === 'verified'"
                                @click="updateStatus('verified')"
                            >
                                <span v-if="isUpdating && student.status !== 'verified'" class="spinner-border spinner-border-sm me-2"></span>
                                Verify Student
                            </button>

                            <button
                                class="btn btn-warning px-4"
                                :disabled="isUpdating || student.status === 'revision_requested'"
                                @click="updateStatus('revision_requested')"
                            >
                                Request Revision
                            </button>

                            <button
                                class="btn btn-danger px-4 ms-md-auto"
                                :disabled="isUpdating || student.status === 'blacklisted'"
                                @click="updateStatus('blacklisted')"
                            >
                                Blacklist
                            </button>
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
textarea.form-control:focus {
    border-color: #0d6efd;
    box-shadow: 0 0 0 0.25rem rgba(13, 110, 253, 0.25);
}
</style>