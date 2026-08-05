<script setup>
import { ref, onMounted } from 'vue';
import { useRoute } from 'vue-router';
import api from '@/api';

const route = useRoute();
const companyUserId = route.params.user_id;

const company = ref(null);

const adminRemarks = ref('');
const isUpdating = ref(false);

const companyFields = [
    { key: 'username', label: 'Username' },
    { key: 'company_name', label: 'Company Name' },
    { key: 'hr_contact', label: 'HR Contact' },
    { key: 'website', label: 'Website' },
    // Removed 'status' and 'admin_remarks' as they are handled in the custom UI below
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

onMounted(async () => {
    try {
        const response = await api.get(`/admin/companies?user_id=${companyUserId}`);
        company.value = response.data;
        adminRemarks.value = company.value.admin_remarks || '';
    } catch (error) {
        console.error('Failed to fetch company profile:', error);
    }
});

const updateStatus = async (newStatus) => {
    isUpdating.value = true;
    try {
        await api.put(`/admin/companyProfile/${companyUserId}/status`, {
            status: newStatus,
            admin_remarks: adminRemarks.value
        });

        company.value.status = newStatus;
        company.value.admin_remarks = adminRemarks.value;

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
        <div v-if="!company" class="d-flex justify-content-center align-items-center py-5">
            <div class="spinner-border text-success" role="status">
                <span class="visually-hidden">Loading...</span>
            </div>
        </div>

        <!-- Main Content -->
        <div v-else class="row g-4 max-w-4xl mx-auto">
            
            <div class="col-12">
                <div class="card shadow bg-white border-0 border-start border-5 border-success">
                    
                    <!-- Header -->
                    <div class="card-header bg-success-subtle text-success-emphasis fw-bold border-bottom-0 d-flex flex-wrap justify-content-between align-items-center py-3">
                        <span class="fs-5">Company Profile</span>
                        <span :class="['badge fs-6', getStatusBadgeClass(company.status)]">
                            {{ company.status.toUpperCase() }}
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
</style>