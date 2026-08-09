<script setup>
import { onMounted, ref } from 'vue';
import api from '@/api';

const student = ref(null);
const isEditing = ref(false);
const isSaving = ref(false);
const message = ref('');
const maxResumeSizeBytes = 2 * 1024 * 1024;
const resumeInput = ref(null);

const form = ref({
    enrollment_no: '',
    full_name: '',
    email: '',
    department: '',
    cgpa: '',
    graduation_year: '',
});

const studentFields = [
    { key: 'enrollment_no', label: 'Enrollment Number' },
    { key: 'username', label: 'Username' },
    { key: 'full_name', label: 'Full Name' },
    { key: 'email', label: 'Email' },
    { key: 'department', label: 'Department' },
    { key: 'cgpa', label: 'CGPA' },
    { key: 'graduation_year', label: 'Graduation Year' },
    { key: 'status', label: 'Current Status' },
    { key: 'admin_remarks', label: 'Admin Remarks' },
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

const resetForm = () => {
    form.value = {
        enrollment_no: student.value?.enrollment_no || '',
        full_name: student.value?.full_name || '',
        email: student.value?.email || '',
        department: student.value?.department || '',
        cgpa: student.value?.cgpa ?? '',
        graduation_year: student.value?.graduation_year ?? '',
    };
};

const fetchStudentProfile = async () => {
    try {
        const response = await api.get('/student/details');
        student.value = response.data;
        resetForm();
    } catch (error) {
        console.error('Error fetching student profile:', error);
    }
};

const startEditing = () => {
    resetForm();
    isEditing.value = true;
    message.value = '';
};

const cancelEditing = () => {
    resetForm();
    isEditing.value = false;
    message.value = '';
};

const saveProfile = async () => {
    isSaving.value = true;
    message.value = '';

    try {
        const response = await api.put('/student/details', form.value);
        message.value = response.data?.message || 'Profile update submitted for review.';
        await fetchStudentProfile();
        isEditing.value = false;
    } catch (error) {
        message.value = error?.response?.data?.message || 'Failed to update profile.';
        console.error('Profile update failed:', error?.response?.data || error);
    } finally {
        isSaving.value = false;
    }
};

const file = ref(null);

const handleFileChange = (event) => {
    file.value = event.target.files[0];
};

const clearResumeSelection = () => {
    file.value = null;

    if (resumeInput.value) {
        resumeInput.value.value = '';
    }
};

const uploadResume = async () => {
    if (!file.value) {
        alert('Please select a file first.');
        return;
    }

    if (file.value.size > maxResumeSizeBytes) {
        alert('Resume is too large. Please upload a file smaller than 2 MB.');
        return;
    }

    const formData = new FormData();
    formData.append('file', file.value);

    try {
        const response = await api.post('/files/resume/upload', formData);
        alert(response.data?.message || 'Resume uploaded successfully.');
        clearResumeSelection();
        await fetchStudentProfile();
    } catch (error) {
        const messageText = error?.response?.data?.message || 'Resume upload failed. Please try again.';
        alert(messageText);
        console.error('Upload failed:', error?.response?.data || error);
    }
};

onMounted(() => {
    fetchStudentProfile();
});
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
                        <button v-if="!isEditing" @click="startEditing" class="btn btn-primary btn-sm px-3 shadow-sm">
                            Edit Profile
                        </button>
                    </div>

                    <!-- Alert Message -->
                    <div v-if="message" class="alert alert-info alert-dismissible fade show m-4 mb-0" role="alert">
                        {{ message }}
                        <button type="button" class="btn-close" @click="message = ''" aria-label="Close"></button>
                    </div>

                    <div class="card-body p-4">
                        
                        <!-- Resume Card Display (Visible in both View and Edit mode) -->
                        <div class="mb-4">
                            <h5 class="text-primary-emphasis mb-3">Resume</h5>
                            <div class="card bg-light border-0">
                                <div class="card-body p-3 d-flex align-items-center gap-3">
                                    <div class="bg-primary bg-opacity-10 text-primary rounded-circle d-flex align-items-center justify-content-center flex-shrink-0" style="width: 48px; height: 48px;">
                                        <span class="fs-4" aria-hidden="true">📄</span>
                                    </div>
                                    <div v-if="hasResume()" class="d-flex flex-column">
                                        <a 
                                            :href="getResumeDownloadUrl()" 
                                            target="_blank" 
                                            rel="noopener" 
                                            class="text-decoration-none fw-bold text-dark stretched-link"
                                            :title="`Open or download ${getResumeFileName()}`"
                                        >
                                            {{ getResumeFileName() }}
                                        </a>
                                        <span class="text-muted small">Click to open or download</span>
                                    </div>
                                    <div v-else class="text-muted">
                                        No resume uploaded yet.
                                    </div>
                                </div>
                            </div>
                        </div>

                        <hr class="text-muted mb-4">

                        <!-- View Mode -->
                        <div v-if="!isEditing">
                            <h5 class="text-primary-emphasis mb-3">Personal Details</h5>
                            <!-- Student Information Grid -->
                            <div class="row row-cols-1 row-cols-md-2 g-4 mb-4">
                                <div v-for="field in studentFields" :key="field.key" class="col">
                                    <div class="text-muted small fw-semibold text-uppercase mb-1">{{ field.label }}</div>
                                    <div class="fw-bold text-dark fs-6">{{ displayValue(student[field.key]) }}</div>
                                </div>
                            </div>

                            <hr class="text-muted mb-4">

                            <!-- Resume Summary Section -->
                            <h5 class="text-primary-emphasis mb-3">Resume Summary</h5>
                            <div class="bg-light p-3 rounded mb-4">
                                <p class="text-dark mb-0">{{ displayValue(student.resume_summary) }}</p>
                            </div>
                        </div>

                        <!-- Edit Mode Form -->
                        <form v-else @submit.prevent="saveProfile">
                            <h5 class="text-primary-emphasis mb-3">Edit Details</h5>
                            
                            <div class="row g-3 mb-4">
                                <div class="col-md-6">
                                    <label for="enrollment_no" class="form-label text-muted small fw-semibold text-uppercase">Enrollment Number</label>
                                    <input id="enrollment_no" v-model="form.enrollment_no" type="text" class="form-control" />
                                </div>

                                <div class="col-md-6">
                                    <label for="full_name" class="form-label text-muted small fw-semibold text-uppercase">Full Name</label>
                                    <input id="full_name" v-model="form.full_name" type="text" class="form-control" />
                                </div>

                                <div class="col-md-6">
                                    <label for="email" class="form-label text-muted small fw-semibold text-uppercase">Email</label>
                                    <input id="email" v-model="form.email" type="email" class="form-control" />
                                </div>

                                <div class="col-md-6">
                                    <label for="department" class="form-label text-muted small fw-semibold text-uppercase">Department</label>
                                    <input id="department" v-model="form.department" type="text" class="form-control" />
                                </div>

                                <div class="col-md-6">
                                    <label for="cgpa" class="form-label text-muted small fw-semibold text-uppercase">CGPA</label>
                                    <input id="cgpa" v-model="form.cgpa" type="number" step="0.01" class="form-control" />
                                </div>

                                <div class="col-md-6">
                                    <label for="graduation_year" class="form-label text-muted small fw-semibold text-uppercase">Graduation Year</label>
                                    <input id="graduation_year" v-model="form.graduation_year" type="number" class="form-control" />
                                </div>
                            </div>

                            <hr class="text-muted mb-4">

                            <!-- Resume Upload Section -->
                            <h5 class="text-primary-emphasis mb-3">Update Resume</h5>
                            <div class="mb-4">
                                <input
                                    id="resume_upload"
                                    ref="resumeInput"
                                    type="file"
                                    accept=".pdf,.docx"
                                    class="form-control mb-3"
                                    @change="handleFileChange"
                                />
                                
                                <div class="d-flex gap-2 align-items-center">
                                    <button type="button" class="btn btn-secondary btn-sm px-3" @click="uploadResume" :disabled="!file">
                                        Upload File
                                    </button>
                                    <button type="button" class="btn btn-outline-secondary btn-sm px-3" @click="clearResumeSelection" :disabled="!file">
                                        Clear Selection
                                    </button>
                                </div>
                            </div>

                            <!-- Action Buttons -->
                            <div class="d-flex flex-column flex-md-row gap-3 mt-5">
                                <button type="submit" class="btn btn-success px-4" :disabled="isSaving">
                                    <span v-if="isSaving" class="spinner-border spinner-border-sm me-2"></span>
                                    {{ isSaving ? 'Saving...' : 'Save Changes' }}
                                </button>
                                <button type="button" class="btn btn-outline-secondary px-4" @click="cancelEditing">
                                    Cancel
                                </button>
                            </div>
                        </form>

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
input.form-control:focus {
    border-color: #0d6efd;
    box-shadow: 0 0 0 0.25rem rgba(13, 110, 253, 0.25);
}
</style>