<script setup>
import { onMounted, ref } from 'vue';
import { useRoute, useRouter } from 'vue-router';
import api from '@/api';

const route = useRoute();
const router = useRouter();
const companyId = route.params.company_id;

const organisation = ref(null);
const organisationFields = [
    { key: 'company_id', label: 'Company ID' },
    { key: 'user_id', label: 'User ID' },
    { key: 'email', label: 'Email' },
    { key: 'website', label: 'Website' },
    { key: 'hr_contact', label: 'HR Contact' },
    { key: 'status', label: 'Status' },
    { key: 'ongoing_drives_count', label: 'Ongoing Drives' },
];

const displayValue = (value) => {
    if (value === null || value === undefined || value === '') {
        return 'Not set';
    }
    return value;
};

const organisationFieldValue = (key) => {
    if (!organisation.value) return 'Not set';

    if (key === 'ongoing_drives_count') {
        return organisation.value.ongoing_drives ? organisation.value.ongoing_drives.length : 0;
    }

    // Fallback to value from the object, but handle missing/empty gracefully
    return displayValue(organisation.value[key]);
};

const loadOrganisation = async () => {
    try {
        const response = await api.get(`/student/organisations/${companyId}`);
        organisation.value = response.data;
    } catch (error) {
        console.error('Error fetching organisation details:', error);
    }
};

const viewDriveDetails = (driveId) => {
    router.push({ name: 'student-drive-details', params: { drive_id: driveId } });
};

const goBack = () => {
    router.push('/student/dashboard');
};

onMounted(() => {
    loadOrganisation();
});
</script>

<template>
    <div class="dashboard-content p-4">

        <!-- Loading State -->
        <div v-if="!organisation" class="d-flex justify-content-center align-items-center py-5">
            <div class="spinner-border text-success" role="status">
                <span class="visually-hidden">Loading...</span>
            </div>
        </div>

        <!-- Main Content -->
        <div v-else class="row g-4 max-w-4xl mx-auto">
            
            <div class="col-12">
                <div class="card shadow bg-white border-0 border-start border-5 border-success">
                    
                    <!-- Header -->
                    <div class="card-header bg-success-subtle text-success-emphasis border-bottom-0 py-3 px-4">
                        <h3 class="fs-4 fw-bold mb-1 mt-2">{{ organisation.company_name }}</h3>
                        <p class="mb-2 text-success-emphasis opacity-75">Explore the company profile and ongoing drives below.</p>
                    </div>

                    <div class="card-body p-4">
                        
                        <!-- Company Details Grid -->
                        <h5 class="text-success-emphasis mb-4">Company Details</h5>
                        <div class="row row-cols-1 row-cols-md-2 g-4 mb-5">
                            <div v-for="field in organisationFields" :key="field.key" class="col">
                                <div class="text-muted small fw-semibold text-uppercase mb-1">{{ field.label }}</div>
                                <div class="fw-bold text-dark fs-6">
                                    {{ organisationFieldValue(field.key) }}
                                </div>
                            </div>
                        </div>

                        <hr class="text-muted mb-4">

                        <!-- Ongoing Drives Section -->
                        <h5 class="text-success-emphasis mb-3">Ongoing Drives</h5>
                        
                        <!-- Empty State -->
                        <div v-if="!organisation.ongoing_drives || organisation.ongoing_drives.length === 0" class="alert alert-light border text-muted p-4 text-center rounded-3">
                            No ongoing drives at the moment.
                        </div>
                        
                        <!-- Drives List -->
                        <div v-else class="list-group shadow-sm">
                            <div 
                                v-for="drive in (organisation.ongoing_drives || [])" 
                                :key="drive.drive_id"
                                class="list-group-item border-light-subtle d-flex flex-column flex-md-row justify-content-between align-items-md-center p-4 gap-3"
                            >
                                <div>
                                    <h6 class="mb-2 fw-bold text-dark fs-5">{{ drive.job_title }}</h6>
                                    <div class="d-flex align-items-center mb-2 small">
                                        <span class="badge bg-warning text-dark me-2">Deadline</span>
                                        <span class="fw-semibold text-muted">{{ new Date(drive.application_deadline).toLocaleDateString() }}</span>
                                    </div>
                                    <div class="small text-muted mt-2">
                                        <strong>Eligibility:</strong> {{ drive.eligibility_criteria || 'No additional eligibility criteria listed.' }}
                                    </div>
                                </div>
                                <div class="mt-2 mt-md-0">
                                    <button 
                                        class="btn btn-success px-4 text-nowrap shadow-sm" 
                                        @click="viewDriveDetails(drive.drive_id)"
                                    >
                                        View Details
                                    </button>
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
    background-color: #f8f9fa;
}
.max-w-4xl {
    max-width: 900px;
}
</style>