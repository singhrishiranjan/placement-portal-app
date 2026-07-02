<script setup>
import { ref, onMounted } from 'vue';
import { useRoute } from 'vue-router'
import api from '@/api';

const route = useRoute();
const companyUserId = route.params.user_id;

const company = ref(null);

const adminRemarks = ref('');
const isUpdating = ref(false);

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
        const response = await api.put(`/admin/companyProfile/${companyUserId}/status`, {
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
        <p><strong>User Id:</strong> {{ company.user_id }}</p>
        <p><strong>Company Id:</strong> {{ company.company_id }}</p>
        <p><strong>Username:</strong> {{ company.username }}</p>
        <p><strong>Company Name:</strong> {{ company.company_name }}</p>
        <p><strong>Website:</strong> {{ company.website }}</p>
        <p><strong>Description:</strong> {{ company.description }}</p>
        <p><strong>Current Status:</strong> {{ company.status }}</p>

        <div>
            <label for="remarks">Admin Remarks:</label>
            <br>
            <textarea id="remarks" v-model="adminRemarks" rows="4" cols="50" placeholder="Enter remarks for revision or blacklisting..."></textarea>
        </div>

        <br>

        <button 
            :disabled="isUpdating || company.status === 'approved'" 
            @click="updateStatus('approved')">
            Approve
        </button>
        
        <button 
            :disabled="isUpdating || company.status === 'revision_requested'" 
            @click="updateStatus('revision_requested')">
            Request Revision
        </button>
        
        <button 
            :disabled="isUpdating || company.status === 'blacklisted'" 
            @click="updateStatus('blacklisted')">
            Blacklist
        </button>
    </div>
    <div v-else>
        <p>Loading company profile...</p>
    </div>
</template>