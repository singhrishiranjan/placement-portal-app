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
    { key: 'user_id', label: 'User ID' },
    { key: 'company_id', label: 'Company ID' },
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
    <div v-if="company">
        <h1>Company Profile</h1>

        <p v-if="message" class="message">{{ message }}</p>

        <div v-if="!isEditing">
            <div v-for="field in companyFields" :key="field.key">
                <p>
                    <strong>{{ field.label }}:</strong> {{ displayValue(company[field.key]) }}
                </p>
            </div>

            <div class="actions">
                <button @click="startEditing">Edit Profile</button>
            </div>
        </div>

        <form v-else @submit.prevent="saveProfile" class="edit-form">
            <div>
                <label for="company_name">Company Name</label>
                <input id="company_name" v-model="form.company_name" type="text" />
            </div>

            <div>
                <label for="email">Email</label>
                <input id="email" v-model="form.email" type="email" />
            </div>

            <div>
                <label for="hr_contact">HR Contact</label>
                <input id="hr_contact" v-model="form.hr_contact" type="text" />
            </div>

            <div>
                <label for="website">Website</label>
                <input id="website" v-model="form.website" type="url" />
            </div>

            <div class="actions">
                <button type="submit" :disabled="isSaving">{{ isSaving ? 'Saving...' : 'Save Changes' }}</button>
                <button type="button" @click="cancelEditing">Cancel</button>
            </div>
        </form>

    </div>

    <div v-else>
        <p>Loading company profile...</p>
    </div>
</template>