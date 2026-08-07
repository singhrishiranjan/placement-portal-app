<script setup>
import { onMounted, ref } from 'vue';
import api from '@/api';
import { useRoute, useRouter } from 'vue-router';

const router = useRouter();
const route = useRoute();
const drive_id = route.params.drive_id;
const drive = ref(null);
const applications = ref([]);
const isUpdating = ref(false);

// Status removed from here to be displayed as a badge in the header instead
const driveFields = [
    { key: 'job_title', label: 'Job Title' },
    { key: 'application_deadline', label: 'Application Deadline' },
    { key: 'job_description', label: 'Job Description' },
    { key: 'eligibility_criteria', label: 'Eligibility Criteria' },
];

const displayValue = (value) => {
    if (value === null || value === undefined || value === '') {
        return 'Not set';
    }
    return value;
};

// Helper for status badge colors
const getStatusBadgeClass = (status) => {
    switch (status?.toLowerCase()) {
        case 'ongoing': return 'bg-success';
        case 'pending': return 'bg-warning text-dark';
        case 'revision_requested': return 'bg-info text-dark';
        case 'cancelled': return 'bg-danger';
        case 'completed': return 'bg-secondary';
        default: return 'bg-secondary';
    }
};

const fetchDriveDetails = async (drive_id) => {
    try {
        const response = await api.get(`/company/drives?drive_id=${drive_id}`);
        drive.value = response.data;
    } catch (error) {
        console.error('Error fetching drive details:', error);
    }
};

const fetchApplications = async (drive_id) => {
    try {
        const response = await api.get(`/company/drives/${drive_id}/applications`);
        applications.value = response.data;
    } catch (error) {
        console.error('Error fetching applications:', error);
    }
};

const reviewApplication = (application_id, drive_id) => {
    router.push(`/company/drive/${drive_id}/application?application_id=${application_id}`);
};

const changeDriveStatus = async (drive_id, status) => {
    isUpdating.value = true;
    try {
        const response = await api.put(`/company/drives/${drive_id}/status`, { status });
        drive.value.status = response.data.status;
    } catch (error) {
        console.error(`Error marking drive as ${status}:`, error);
    } finally {
        isUpdating.value = false;
    }
};

onMounted(() => {
    fetchDriveDetails(drive_id);
    fetchApplications(drive_id);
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
            
            <!-- Drive Details Card -->
            <div class="col-12">
                <div class="card shadow bg-white border-0 border-start border-5 border-info">
                    
                    <!-- Header -->
                    <div class="card-header bg-info-subtle text-info-emphasis fw-bold border-bottom-0 d-flex flex-wrap justify-content-between align-items-center py-3">
                        <span class="fs-5">Drive Details</span>
                        <span :class="['badge fs-6', getStatusBadgeClass(drive.status)]">
                            {{ drive.status.toUpperCase() }}
                        </span>
                    </div>

                    <div class="card-body p-4">
                        
                        <!-- Drive Information Grid -->
                        <div class="row row-cols-1 row-cols-md-2 g-4 mb-5">
                            <div 
                                v-for="field in driveFields" 
                                :key="field.key" 
                                :class="['col', { 'col-md-12': ['job_description', 'eligibility_criteria'].includes(field.key) }]"
                            >
                                <div class="text-muted small fw-semibold text-uppercase mb-1">{{ field.label }}</div>
                                
                                <!-- Preserve formatting for longer text fields -->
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
                        </div>

                        <hr class="text-muted mb-4">

                        <!-- Company Actions Section -->
                        <h5 class="text-info-emphasis mb-3">Drive Actions</h5>
                        
                        <!-- Action Buttons -->
                        <div class="d-flex flex-column flex-md-row gap-3">
                            <button
                                class="btn btn-success px-4"
                                :disabled="isUpdating || drive.status === 'ongoing'"
                                @click="changeDriveStatus(drive_id, 'ongoing')"
                            >
                                <span v-if="isUpdating && drive.status !== 'ongoing'" class="spinner-border spinner-border-sm me-2"></span>
                                Mark Drive as Ongoing
                            </button>

                            <button
                                class="btn btn-secondary px-4"
                                :disabled="isUpdating || drive.status === 'completed'"
                                @click="changeDriveStatus(drive_id, 'completed')"
                            >
                                <span v-if="isUpdating && drive.status !== 'completed'" class="spinner-border spinner-border-sm me-2"></span>
                                Mark Drive as Completed
                            </button>
                        </div>
                    </div>
                </div>
            </div>

            <!-- Applications Card (Changed to Yellow/Warning Scheme) -->
            <div class="col-12">
                <div class="card shadow bg-white border-0 border-start border-5 border-warning">
                    <div class="card-header bg-warning-subtle text-warning-emphasis fw-bold border-bottom-0 py-3">
                        <span class="fs-5">Applications</span>
                        <span class="badge bg-warning text-dark ms-2">{{ applications.length }}</span>
                    </div>

                    <div class="card-body p-4">
                        <div v-if="applications.length > 0" class="list-group list-group-flush">
                            <div 
                                v-for="application in applications" 
                                :key="application.application_id"
                                class="list-group-item d-flex flex-column flex-md-row justify-content-between align-items-md-center py-3 px-0 border-bottom gap-3"
                            >
                                <div>
                                    <div class="fw-bold text-dark fs-6 mb-1">
                                        {{ application.student_full_name }} 
                                        <span class="text-muted fw-normal ms-1">({{ application.student_enrollment_no }})</span>
                                    </div>
                                    <div class="d-flex align-items-center gap-2">
                                        <span class="badge bg-secondary text-capitalize">{{ application.status }}</span>
                                        <span v-if="application.selected_at" class="text-success small fw-semibold">
                                            Selected: {{ application.selected_at }}
                                        </span>
                                    </div>
                                </div>
                                <!-- Used btn-warning (solid) instead of outline to maintain readability on a white background -->
                                <button 
                                    class="btn btn-warning px-4" 
                                    @click="reviewApplication(application.application_id, application.drive_id)"
                                >
                                    Review Application
                                </button>
                            </div>
                        </div>
                        
                        <!-- Empty State for Applications -->
                        <div v-else class="text-center text-muted py-5">
                            <p class="mb-0 fs-5">No applications received yet.</p>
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