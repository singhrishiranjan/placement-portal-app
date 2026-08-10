<script setup>
import { ref, onMounted } from 'vue';
import { useRoute, useRouter } from 'vue-router';
import api from '@/api';

const route = useRoute();
const router = useRouter();
const driveId = route.params.drive_id;
const drive = ref(null);
const applications = ref([]);

const adminRemarks = ref('');
const isUpdating = ref(false);
const isLoadingApplications = ref(false);
const errorMessage = ref('');

const driveFields = [
    { key: 'company_name', label: 'Company Name' },
    { key: 'job_title', label: 'Job Title' },
    { key: 'application_deadline', label: 'Application Deadline' },
    { key: 'job_description', label: 'Job Description' },
    { key: 'eligibility_criteria', label: 'Eligibility Criteria' }
];

const displayValue = (value) => {
    if (value === null || value === undefined || value === '') {
        return 'Not set';
    }
    return value;
};

// Helper for status badge colors
const getStatusBadgeClass = (status) => {
    switch (status) {
        case 'ongoing': return 'bg-info';
        case 'pending': return 'bg-warning text-dark';
        case 'revision_requested': return 'bg-info text-dark';
        case 'cancelled': return 'bg-danger';
        case 'completed': return 'bg-secondary';
        default: return 'bg-secondary';
    }
};

// Helper for application status badge colors (yellow/warning)
const getApplicationStatusBadgeClass = (status) => {
    switch (status?.toLowerCase()) {
        case 'selected': 
        case 'hired':
        case 'approved': 
            return 'bg-success';
        case 'pending': 
        case 'in_progress':
        case 'applied':
            return 'bg-warning text-dark';
        case 'shortlisted':
            return 'bg-info text-dark';
        case 'rejected': 
            return 'bg-danger';
        case 'waiting':
            return 'bg-secondary';
        default: 
            return 'bg-secondary';
    }
};

const loadDrive = async () => {
    try {
        const response = await api.get(`/admin/drives?drive_id=${driveId}`);
        drive.value = response.data;
        adminRemarks.value = drive.value.admin_remarks || '';
        // Load applications after drive is loaded
        await loadApplications();
    } catch (error) {
        console.error('Failed to fetch drive details:', error);
        errorMessage.value = error?.response?.data?.message || 'Failed to load drive details.';
    }
};

const loadApplications = async () => {
    if (!driveId) return;

    isLoadingApplications.value = true;
    try {
        const response = await api.get(`/admin/applications?drive_id=${driveId}`);
        applications.value = response.data?.results || [];
    } catch (error) {
        console.error('Failed to fetch applications:', error);
        applications.value = [];
    } finally {
        isLoadingApplications.value = false;
    }
};

const viewApplication = (applicationId) => {
    router.push(`/admin/ApplicationProfile/${applicationId}`);
};

const updateStatus = async (newStatus) => {
    isUpdating.value = true;
    try {
        await api.put(`/admin/driveDetails/${driveId}/status`, {
            status: newStatus,
            admin_remarks: adminRemarks.value
        });

        drive.value.status = newStatus;
        drive.value.admin_remarks = adminRemarks.value;
    } catch (error) {
        console.error('Failed to update drive status:', error);
        alert('An error occurred while updating drive status.');
    } finally {
        isUpdating.value = false;
    }
};

onMounted(() => {
    loadDrive();
});
</script>

<template>
    <div class="dashboard-content p-4">
        
        <!-- Loading State -->
        <div v-if="!drive && !errorMessage" class="d-flex justify-content-center align-items-center py-5">
            <div class="spinner-border text-info" role="status">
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
                        </div>

                        <hr class="text-muted mb-4">

                        <!-- Admin Actions Section -->
                        <h5 class="text-info-emphasis mb-3">Admin Actions</h5>
                        
                        <div class="mb-4">
                            <label for="remarks" class="form-label text-muted small fw-semibold text-uppercase">Admin Remarks</label>
                            <textarea 
                                id="remarks" 
                                class="form-control info-focus" 
                                v-model="adminRemarks" 
                                rows="3" 
                                placeholder="Enter remarks for revision or cancellation..."
                            ></textarea>
                        </div>

                        <!-- Action Buttons -->
                        <div class="d-flex flex-column flex-md-row gap-3">
                            <button
                                class="btn btn-success px-4"
                                :disabled="isUpdating || drive.status === 'ongoing'"
                                @click="updateStatus('ongoing')"
                            >
                                <span v-if="isUpdating && drive.status !== 'ongoing'" class="spinner-border spinner-border-sm me-2"></span>
                                Approve Drive
                            </button>

                            <button
                                class="btn btn-warning px-4"
                                :disabled="isUpdating || drive.status === 'revision_requested'"
                                @click="updateStatus('revision_requested')"
                            >
                                Request Revision
                            </button>

                            <button
                                class="btn btn-danger px-4 ms-md-auto"
                                :disabled="isUpdating || drive.status === 'cancelled'"
                                @click="updateStatus('cancelled')"
                            >
                                Cancel Drive
                            </button>
                        </div>

                    </div>
                </div>
            </div>

            <!-- Applications Card (Yellow/Warning Scheme) -->
            <div class="col-12">
                <div class="card shadow bg-white border-0 border-start border-5 border-warning">
                    <div class="card-header bg-warning-subtle text-warning-emphasis fw-bold border-bottom-0 d-flex flex-wrap justify-content-between align-items-center py-3">
                        <span class="fs-5">Applications</span>
                        <span class="badge bg-warning text-dark">{{ applications.length }}</span>
                    </div>

                    <div class="card-body p-4">
                        <!-- Loading State for Applications -->
                        <div v-if="isLoadingApplications" class="d-flex justify-content-center align-items-center py-5">
                            <div class="spinner-border text-warning" role="status">
                                <span class="visually-hidden">Loading applications...</span>
                            </div>
                        </div>

                        <div v-else-if="applications.length > 0" class="list-group list-group-flush">
                            <div 
                                v-for="application in applications" 
                                :key="application.application_id"
                                class="list-group-item d-flex flex-column flex-md-row justify-content-between align-items-md-center py-3 px-0 border-bottom gap-3"
                            >
                                <div class="flex-grow-1">
                                    <div class="fw-bold text-dark fs-6 mb-1">
                                        {{ application.student_full_name }} 
                                        <span class="text-muted fw-normal ms-1">({{ application.student_enrollment_no }})</span>
                                    </div>
                                    <div class="d-flex align-items-center gap-2 flex-wrap">
                                        <span :class="['badge', getApplicationStatusBadgeClass(application.status)]">
                                            {{ (application.status || 'applied').toUpperCase() }}
                                        </span>
                                        <span class="text-muted small">
                                            Applied: {{ new Date(application.applied_on).toLocaleDateString() }}
                                        </span>
                                        <span v-if="application.selected_at" class="text-success small fw-semibold">
                                            Selected: {{ new Date(application.selected_at).toLocaleDateString() }}
                                        </span>
                                    </div>
                                </div>
                                <button 
                                    class="btn btn-warning px-4" 
                                    @click="viewApplication(application.application_id)"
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
/* Custom cyan/info focus ring for the textarea to match the drive theme */
textarea.info-focus:focus {
    border-color: #0dcaf0;
    box-shadow: 0 0 0 0.25rem rgba(13, 202, 240, 0.25);
}
</style>
