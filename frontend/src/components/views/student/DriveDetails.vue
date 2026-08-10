<script setup>
import { onMounted, ref } from 'vue';
import { useRoute, useRouter } from 'vue-router';
import api from '@/api';

const route = useRoute();
const router = useRouter();
const driveId = route.params.drive_id;

const drive = ref(null);
const isSubmitting = ref(false);

const driveFields = [
    { key: 'company_name', label: 'Company' },
    { key: 'job_title', label: 'Job Title' },
    { key: 'job_description', label: 'Description' },
    { key: 'eligibility_criteria', label: 'Eligibility Criteria' },
    { key: 'application_deadline', label: 'Application Deadline' },
    { key: 'status', label: 'Status' },
    { key: 'application_status', label: 'Your Application Status' },
];

const displayValue = (value) => {
    if (value === null || value === undefined || value === '') {
        return 'Not set';
    }
    return value;
};

const loadDrive = async () => {
    try {
        const response = await api.get(`/student/drives/${driveId}`);
        drive.value = response.data;
    } catch (error) {
        console.error('Error fetching drive details:', error);
    }
};

const applyToDrive = async () => {
    isSubmitting.value = true;
    try {
        const response = await api.post(`/student/drives/${driveId}/apply`);
        drive.value.application_status = 'Applied';
        drive.value.has_applied = true;
        alert(response.data.message || 'Application submitted successfully!');
    } catch (error) {
        const data = error?.response?.data;
        const message = data?.message || data?.error || 'An error occurred while applying for the drive.';
        alert(message);
    } finally {
        isSubmitting.value = false;
    }
};

const goBack = () => {
    router.push('/student/dashboard');
};

onMounted(() => {
    loadDrive();
});
</script>
<template>
    <div class="dashboard-content p-4">

        <!-- Loading State -->
        <div v-if="!drive" class="d-flex justify-content-center align-items-center py-5">
            <div class="spinner-border text-info" role="status">
                <span class="visually-hidden">Loading...</span>
            </div>
        </div>

        <!-- Main Content -->
        <div v-else class="row g-4 max-w-4xl mx-auto">
            
            <div class="col-12">
                <div class="card shadow bg-white border-0 border-start border-5 border-info">
                    
                    <!-- Header -->
                    <div class="card-header bg-info-subtle text-info-emphasis fw-bold border-bottom-0 d-flex flex-wrap justify-content-between align-items-center py-3">
                        <span class="fs-5">Drive Details</span>
                        <span v-if="drive.status" :class="['badge fs-6', getStatusBadgeClass ? getStatusBadgeClass(drive.status) : 'bg-info text-dark']">
                            {{ drive.status.toUpperCase() }}
                        </span>
                    </div>

                    <div class="card-body p-4">
                        
                        <!-- Drive Information Grid -->
                        <div class="row row-cols-1 row-cols-md-2 g-4 mb-4">
                            <div 
                                v-for="field in driveFields" 
                                :key="field.key" 
                                :class="['col', { 'col-md-12': ['job_description', 'eligibility_criteria'].includes(field.key) }]"
                            >
                                <div class="text-muted small fw-semibold text-uppercase mb-1">{{ field.label }}</div>
                                
                                <!-- Preserve formatting for longer text fields like Job Description -->
                                <div 
                                    v-if="['job_description', 'eligibility_criteria'].includes(field.key)" 
                                    class="text-dark fs-6" 
                                    style="white-space: pre-wrap;"
                                >
                                    {{ displayValue(drive[field.key]) }}
                                </div>
                                <div v-else class="fw-bold text-dark fs-6">
                                    {{ displayValue(drive[field.key]) }}
                                </div>
                            </div>

                            <!-- Selected At (Conditionally Rendered) -->
                            <div v-if="drive.selected_at" class="col col-md-12">
                                <div class="text-muted small fw-semibold text-uppercase mb-1">Selected Status</div>
                                <div class="fw-bold text-success fs-6">
                                    Selected on {{ new Date(drive.selected_at).toLocaleString() }}
                                </div>
                            </div>
                        </div>

                        <hr class="text-muted mb-4">

                        <!-- Action Section -->
                        <h5 class="text-info-emphasis mb-3">Application Status</h5>
                        
                        <div v-if="!drive.has_applied" class="d-flex flex-column flex-md-row align-items-md-center gap-3">
                            <button
                                class="btn btn-info text-white px-4 py-2 fw-semibold shadow-sm"
                                :disabled="isSubmitting || drive.status !== 'ongoing'"
                                @click="applyToDrive"
                            >
                                <span v-if="isSubmitting" class="spinner-border spinner-border-sm me-2"></span>
                                Apply to Drive
                            </button>
                            
                            <span v-if="drive.status !== 'ongoing'" class="text-danger small fw-semibold">
                                This drive is not currently accepting applications.
                            </span>
                        </div>

                        <div v-else class="alert alert-success d-flex align-items-center mb-0 shadow-sm border-0" role="alert">
                            <svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" fill="currentColor" class="bi bi-check-circle-fill me-3 flex-shrink-0" viewBox="0 0 16 16">
                              <path d="M16 8A8 8 0 1 1 0 8a8 8 0 0 1 16 0zm-3.97-3.03a.75.75 0 0 0-1.08.022L7.477 9.417 5.384 7.323a.75.75 0 0 0-1.06 1.06L6.97 11.03a.75.75 0 0 0 1.079-.02l3.992-4.99a.75.75 0 0 0-.01-1.05z"/>
                            </svg>
                            <div>
                                <strong>Application Submitted!</strong> You have already applied to this drive.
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
/* Ensure the info button has good contrast and accessibility rings */
.btn-info {
    background-color: #0dcaf0;
    border-color: #0dcaf0;
}
.btn-info:hover {
    background-color: #0bacce;
    border-color: #0a9ebf;
}
.btn-info:focus, .btn-outline-secondary:focus {
    box-shadow: 0 0 0 0.25rem rgba(13, 202, 240, 0.25);
}
</style>