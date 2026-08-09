<script setup>
import { ref, onMounted, watch } from 'vue';
import { useRoute, useRouter } from 'vue-router';
import api from '@/api';

const route = useRoute();
const router = useRouter();
const companyUserId = ref(route.params.user_id);

const company = ref(null);
const drives = ref([]);
const adminRemarks = ref('');
const isUpdating = ref(false);
const isLoading = ref(true);
const isDrivesLoading = ref(false);
const errorMessage = ref('');

const companyFields = [
    { key: 'username', label: 'Username' },
    { key: 'company_name', label: 'Company Name' },
    { key: 'hr_contact', label: 'HR Contact' },
    { key: 'website', label: 'Website' }
];

const displayValue = (value) => {
    if (value === null || value === undefined || value === '') {
        return 'Not set';
    }
    return value;
};

// Helper for status badge colors (using company terminology like 'approved')
const getStatusBadgeClass = (status) => {
    switch (status) {
        case 'approved': return 'bg-success';
        case 'pending': return 'bg-warning text-dark';
        case 'revision_requested': return 'bg-info text-dark';
        case 'blacklisted': return 'bg-danger';
        default: return 'bg-secondary';
    }
};

// Helper for drive status badge colors
const getDriveStatusBadgeClass = (status) => {
    switch (status) {
        case 'ongoing': return 'bg-info';
        case 'pending': return 'bg-warning text-dark';
        case 'revision_requested': return 'bg-info text-dark';
        case 'cancelled': return 'bg-danger';
        case 'completed': return 'bg-secondary';
        default: return 'bg-secondary';
    }
};

const loadCompanyProfile = async () => {
    isLoading.value = true;
    errorMessage.value = '';
    company.value = null;

    try {
        const response = await api.get(`/admin/companies?user_id=${companyUserId.value}`);

        if (response?.data && typeof response.data === 'object' && !Array.isArray(response.data)) {
            company.value = response.data;
            adminRemarks.value = company.value.admin_remarks || '';
            // Load drives after company is loaded
            await loadCompanyDrives();
        } else {
            throw new Error('Unexpected company profile response format.');
        }
    } catch (error) {
        console.error('Failed to fetch company profile:', error);
        errorMessage.value = error?.response?.data?.message || 'Failed to load company profile.';
    } finally {
        isLoading.value = false;
    }
};

const loadCompanyDrives = async () => {
    if (!company.value || !company.value.company_id) return;

    isDrivesLoading.value = true;
    try {
        const response = await api.get(`/admin/drives?company_id=${company.value.company_id}`);
        drives.value = response.data?.results || [];
    } catch (error) {
        console.error('Failed to fetch company drives:', error);
    } finally {
        isDrivesLoading.value = false;
    }
};

const viewDrive = (driveId) => {
    router.push(`/admin/DriveProfile/${driveId}`);
};

onMounted(() => {
    companyUserId.value = route.params.user_id;
    loadCompanyProfile();
});

watch(
    () => route.params.user_id,
    (newUserId) => {
        companyUserId.value = newUserId;
        loadCompanyProfile();
    }
);

const updateStatus = async (newStatus) => {
    if (!company.value) return;

    isUpdating.value = true;
    try {
        await api.put(`/admin/companyProfile/${companyUserId.value}/status`, {
            status: newStatus,
            admin_remarks: adminRemarks.value
        });

        company.value.status = newStatus;
        company.value.admin_remarks = adminRemarks.value;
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
        <div v-if="isLoading" class="d-flex justify-content-center align-items-center py-5">
            <div class="spinner-border text-success" role="status">
                <span class="visually-hidden">Loading...</span>
            </div>
        </div>

        <div v-else-if="errorMessage" class="alert alert-danger mx-auto max-w-4xl" role="alert">
            {{ errorMessage }}
        </div>

        <!-- Main Content -->
        <div v-else class="row g-4 max-w-4xl mx-auto">
            
            <div class="col-12">
                <div class="card shadow bg-white border-0 border-start border-5 border-success">
                    
                    <!-- Header -->
                    <div class="card-header bg-success-subtle text-success-emphasis fw-bold border-bottom-0 d-flex flex-wrap justify-content-between align-items-center py-3">
                        <span class="fs-5">Company Profile</span>
                        <span :class="['badge fs-6', getStatusBadgeClass(company.status)]">
                            {{ (company.status || 'pending').toUpperCase() }}
                        </span>
                    </div>

                    <div class="card-body p-4">
                        
                        <!-- Company Information Grid -->
                        <div class="row row-cols-1 row-cols-md-2 g-4 mb-5">
                            <div v-for="field in companyFields" :key="field.key" class="col">
                                <div class="text-muted small fw-semibold text-uppercase mb-1">{{ field.label }}</div>
                                
                                <!-- Special rendering for website so it becomes a clickable link -->
                                <div v-if="field.key === 'website' && company[field.key]" class="fw-bold fs-6">
                                    <a :href="company[field.key]" target="_blank" class="text-decoration-none text-success">
                                        {{ displayValue(company[field.key]) }}
                                    </a>
                                </div>
                                <div v-else class="fw-bold text-dark fs-6">
                                    {{ displayValue(company[field.key]) }}
                                </div>
                            </div>
                        </div>

                        <hr class="text-muted mb-4">

                        <!-- Admin Actions Section -->
                        <h5 class="text-success-emphasis mb-3">Admin Actions</h5>
                        
                        <div class="mb-4">
                            <label for="remarks" class="form-label text-muted small fw-semibold text-uppercase">Admin Remarks</label>
                            <textarea 
                                id="remarks" 
                                class="form-control success-focus" 
                                v-model="adminRemarks" 
                                rows="3" 
                                placeholder="Enter remarks for revision or blacklisting..."
                            ></textarea>
                        </div>

                        <!-- Action Buttons -->
                        <div class="d-flex flex-column flex-md-row gap-3">
                            <button
                                class="btn btn-success px-4"
                                :disabled="isUpdating || company.status === 'approved'"
                                @click="updateStatus('approved')"
                            >
                                <span v-if="isUpdating && company.status !== 'approved'" class="spinner-border spinner-border-sm me-2"></span>
                                Approve Company
                            </button>

                            <button
                                class="btn btn-warning px-4"
                                :disabled="isUpdating || company.status === 'revision_requested'"
                                @click="updateStatus('revision_requested')"
                            >
                                Request Revision
                            </button>

                            <button
                                class="btn btn-danger px-4 ms-md-auto"
                                :disabled="isUpdating || company.status === 'blacklisted'"
                                @click="updateStatus('blacklisted')"
                            >
                                Blacklist
                            </button>
                        </div>

                    </div>
                </div>
            </div>

            <!-- Drives Section (Cyan/Info Scheme) -->
            <div class="col-12">
                <div class="card shadow bg-white border-0 border-start border-5 border-info">
                    <div class="card-header bg-info-subtle text-info-emphasis fw-bold border-bottom-0 d-flex flex-wrap justify-content-between align-items-center py-3">
                        <span class="fs-5">Placement Drives</span>
                        <span class="badge bg-info text-dark">{{ drives.length }}</span>
                    </div>

                    <div class="card-body p-4">
                        <!-- Loading State for Drives -->
                        <div v-if="isDrivesLoading" class="d-flex justify-content-center align-items-center py-5">
                            <div class="spinner-border text-info" role="status">
                                <span class="visually-hidden">Loading drives...</span>
                            </div>
                        </div>

                        <div v-else-if="drives.length > 0" class="list-group list-group-flush">
                            <div 
                                v-for="drive in drives" 
                                :key="drive.drive_id"
                                class="list-group-item d-flex flex-column flex-md-row justify-content-between align-items-md-center py-3 px-0 border-bottom gap-3 cursor-pointer hover-drive"
                                @click="viewDrive(drive.drive_id)"
                            >
                                <div class="flex-grow-1">
                                    <div class="fw-bold text-dark fs-6 mb-1">
                                        {{ drive.job_title }}
                                    </div>
                                    <div class="d-flex align-items-center gap-2 flex-wrap">
                                        <span :class="['badge', getDriveStatusBadgeClass(drive.status)]">
                                            {{ (drive.status || 'pending').toUpperCase() }}
                                        </span>
                                        <span class="text-muted small">
                                            Deadline: {{ new Date(drive.application_deadline).toLocaleDateString() }}
                                        </span>
                                    </div>
                                </div>
                                <button 
                                    class="btn btn-info px-4" 
                                    @click.stop="viewDrive(drive.drive_id)"
                                >
                                    View Details
                                </button>
                            </div>
                        </div>
                        
                        <!-- Empty State for Drives -->
                        <div v-else class="text-center text-muted py-5">
                            <p class="mb-0 fs-5">No placement drives found for this company.</p>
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
/* Custom green focus ring for the textarea to match the company theme */
textarea.success-focus:focus {
    border-color: #198754;
    box-shadow: 0 0 0 0.25rem rgba(25, 135, 84, 0.25);
}

/* Hover effect for drive items */
.hover-drive {
    cursor: pointer;
    transition: background-color 0.2s ease;
}

.hover-drive:hover {
    background-color: #f8f9fa;
}
</style>