<script setup>
import { ref, onMounted } from 'vue';
import { useRoute } from 'vue-router';
import api from '@/api';

const route = useRoute();
const driveId = route.params.drive_id;
const drive = ref(null);

const adminRemarks = ref('');
const isUpdating = ref(false);

onMounted(async () => {
    try {
        const response = await api.get(`/admin/drives?drive_id=${driveId}`);
        drive.value = response.data;
        adminRemarks.value = drive.value.admin_remarks;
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
        <p><strong>Drive ID:</strong> {{ drive.drive_id }}</p>
        <p><strong>Company ID:</strong> {{ drive.company_id }}</p>
        <p><strong>Job Title:</strong> {{ drive.job_title }}</p>
        <p><strong>Job Description:</strong> {{ drive.job_description }}</p>
        <p><strong>Eligibility Criteria:</strong> {{ drive.eligibility_criteria }}</p>
        <p><strong>Application Deadline:</strong> {{ drive.application_deadline }}</p>
        <p><strong>Status:</strong> {{ drive.status }}</p>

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