<script setup>
import { ref, onMounted } from 'vue';
import { useRoute } from 'vue-router';
import api from '@/api';

const route = useRoute();
const driveId = route.params.drive_id;
const drive = ref(null);

const adminRemarks = ref('');
const isUpdating = ref(false);

const driveFields = [
    { key: 'drive_id', label: 'Drive ID' },
    { key: 'company_id', label: 'Company ID' },
    { key: 'job_title', label: 'Job Title' },
    { key: 'job_description', label: 'Job Description' },
    { key: 'eligibility_criteria', label: 'Eligibility Criteria' },
    { key: 'application_deadline', label: 'Application Deadline' },
    { key: 'status', label: 'Status' },
];

const displayValue = (value) => {
    if (value === null || value === undefined || value === '') {
        return 'Not set';
    }
    return value;
};

onMounted(async () => {
    try {
        const response = await api.get(`/admin/drives?drive_id=${driveId}`);
        drive.value = response.data;
        adminRemarks.value = drive.value.admin_remarks || '';
    } catch (error) {
        console.error('Failed to fetch drive details:', error);
    }
});

const updateStatus = async (newStatus) => {
    isUpdating.value = true;
    try {
        await api.put(`/admin/driveDetails/${driveId}/status`, {
            status: newStatus,
            admin_remarks: adminRemarks.value
        });

        drive.value.status = newStatus;
        drive.value.admin_remarks = adminRemarks.value;

        alert(`Drive status successfully updated to: ${newStatus}`);
    } catch (error) {
        console.error('Failed to update drive status:', error);
        alert('An error occurred while updating drive status.');
    } finally {
        isUpdating.value = false;
    }
};
</script>

<template>
    <div v-if="drive">
        <h1>Drive Details</h1>

        <div v-for="field in driveFields" :key="field.key">
            <p>
                <strong>{{ field.label }}:</strong> {{ displayValue(drive[field.key]) }}
            </p>
        </div>

        <div>
            <label for="remarks">Admin Remarks:</label>
            <br />
            <textarea
                id="remarks"
                v-model="adminRemarks"
                rows="4"
                cols="50"
                placeholder="Enter remarks for revision or cancellation..."
            ></textarea>
        </div>

        <br />

        <button
            :disabled="isUpdating || drive.status === 'ongoing'"
            @click="updateStatus('ongoing')"
        >
            Approve
        </button>

        <button
            :disabled="isUpdating || drive.status === 'revision_requested'"
            @click="updateStatus('revision_requested')"
        >
            Request Revision
        </button>

        <button
            :disabled="isUpdating || drive.status === 'cancelled'"
            @click="updateStatus('cancelled')"
        >
            Cancel Drive
        </button>
    </div>

    <div v-else>
        <p>Loading drive details...</p>
    </div>
</template>