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
    { key: 'user_id', label: 'User ID' },
    { key: 'company_id', label: 'Company ID' },
    { key: 'username', label: 'Username' },
    { key: 'company_name', label: 'Company Name' },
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

        alert(`Status successfully updated to: ${newStatus}`);
    } catch (error) {
        console.error('Failed to update status:', error);
        alert('An error occurred while updating the status.');
    } finally {
        isUpdating.value = false;
    }
};
</script>

<template>
    <div v-if="company">
        <h1>Company Profile</h1>

        <div v-for="field in companyFields" :key="field.key">
            <p>
                <strong>{{ field.label }}:</strong> {{ displayValue(company[field.key]) }}
            </p>
        </div>

        <div>
            <label for="remarks">Admin Remarks:</label>
            <br>
            <textarea id="remarks" v-model="adminRemarks" rows="4" cols="50" placeholder="Enter remarks for revision or blacklisting..."></textarea>
        </div>

        <br>

        <button
            :disabled="isUpdating || company.status === 'approved'"
            @click="updateStatus('approved')"
        >
            Approve
        </button>

        <button
            :disabled="isUpdating || company.status === 'revision_requested'"
            @click="updateStatus('revision_requested')"
        >
            Request Revision
        </button>

        <button
            :disabled="isUpdating || company.status === 'blacklisted'"
            @click="updateStatus('blacklisted')"
        >
            Blacklist
        </button>
    </div>
    <div v-else>
        <p>Loading company profile...</p>
    </div>
</template>