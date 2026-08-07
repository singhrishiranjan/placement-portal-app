<script setup>
import { onMounted, ref } from 'vue';
import api from '@/api';

const company = ref(null);
const isEditing = ref(false);
const isSaving = ref(false);
const message = ref('');

const form = ref({
    company_name: '',
    email: '',
    hr_contact: '',
    website: '',
});

const companyFields = [
    { key: 'company_name', label: 'Company Name' },
    { key: 'email', label: 'Email' },
    { key: 'hr_contact', label: 'HR Contact' },
    { key: 'website', label: 'Website' },
    { key: 'status', label: 'Current Status' },
    { key: 'admin_remarks', label: 'Admin Remarks' },
];

const displayValue = (value) => {
    if (value === null || value === undefined || value === '') {
        return 'Not set';
    }
    return value;
};

const resetForm = () => {
    form.value = {
        company_name: company.value?.company_name || '',
        email: company.value?.email || '',
        hr_contact: company.value?.hr_contact || '',
        website: company.value?.website || '',
    };
};

const fetchCompanyProfile = async () => {
    try {
        const response = await api.get('/company/details');
        company.value = response.data;
        resetForm();
    } catch (error) {
        console.error('Error fetching company profile:', error);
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
        const response = await api.put('/company/details', form.value);
        message.value = response.data?.message || 'Profile update submitted for review.';
        await fetchCompanyProfile();
        isEditing.value = false;
    } catch (error) {
        message.value = error?.response?.data?.message || 'Failed to update profile.';
        console.error('Company profile update failed:', error?.response?.data || error);
    } finally {
        isSaving.value = false;
    }
};

onMounted(() => {
    fetchCompanyProfile();
});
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
                        <!-- Status Badge (Optional based on your data) -->
                        <span v-if="company.status" class="badge bg-success bg-opacity-75 fs-6 text-white">
                            {{ company.status.toUpperCase() }}
                        </span>
                    </div>

                    <div class="card-body p-4">
                        
                        <!-- Alert Message -->
                        <div v-if="message" class="alert alert-info border-0 shadow-sm mb-4" role="alert">
                            {{ message }}
                        </div>

                        <!-- View Mode -->
                        <div v-if="!isEditing">
                            <!-- Company Information Grid -->
                            <div class="row row-cols-1 row-cols-md-2 g-4 mb-4">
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

                            <!-- Action Buttons -->
                            <div class="d-flex gap-3">
                                <button class="btn btn-success px-4" @click="startEditing">
                                    Edit Profile
                                </button>
                            </div>
                        </div>

                        <!-- Edit Mode -->
                        <form v-else @submit.prevent="saveProfile" class="edit-form">
                            <div class="row row-cols-1 row-cols-md-2 g-4 mb-4">
                                <div class="col">
                                    <label for="company_name" class="form-label text-muted small fw-semibold text-uppercase">Company Name</label>
                                    <input id="company_name" v-model="form.company_name" type="text" class="form-control success-focus" />
                                </div>

                                <div class="col">
                                    <label for="email" class="form-label text-muted small fw-semibold text-uppercase">Email</label>
                                    <input id="email" v-model="form.email" type="email" class="form-control success-focus" />
                                </div>

                                <div class="col">
                                    <label for="hr_contact" class="form-label text-muted small fw-semibold text-uppercase">HR Contact</label>
                                    <input id="hr_contact" v-model="form.hr_contact" type="text" class="form-control success-focus" />
                                </div>

                                <div class="col">
                                    <label for="website" class="form-label text-muted small fw-semibold text-uppercase">Website</label>
                                    <input id="website" v-model="form.website" type="url" class="form-control success-focus" />
                                </div>
                            </div>

                            <hr class="text-muted mb-4">

                            <!-- Action Buttons -->
                            <div class="d-flex flex-column flex-md-row gap-3">
                                <button type="submit" class="btn btn-success px-4" :disabled="isSaving">
                                    <span v-if="isSaving" class="spinner-border spinner-border-sm me-2"></span>
                                    {{ isSaving ? 'Saving...' : 'Save Changes' }}
                                </button>
                                <button type="button" class="btn btn-secondary px-4" @click="cancelEditing" :disabled="isSaving">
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

/* Custom green focus ring for the inputs to match the company theme */
.success-focus:focus {
    border-color: #198754;
    box-shadow: 0 0 0 0.25rem rgba(25, 135, 84, 0.25);
    outline: none;
}
</style>