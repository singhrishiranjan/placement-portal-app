<script setup>
import { ref, onMounted } from 'vue';
import { useRoute } from 'vue-router';
import api from '@/api';

const route = useRoute();
const studentUserId = route.params.user_id;
const student = ref(null);

const adminRemarks = ref('');
const isUpdating = ref(false);

const studentFields = [
    { key: 'student_id', label: 'Student ID' },
    { key: 'user_id', label: 'User ID' },
    { key: 'enrollment_no', label: 'Enrollment Number' },
    { key: 'username', label: 'Username' },
    { key: 'full_name', label: 'Full Name' },
    { key: 'department', label: 'Department' },
    { key: 'cgpa', label: 'CGPA' },
    { key: 'graduation_year', label: 'Graduation Year' },
    { key: 'resume_file_path', label: 'Resume File Path' },
    { key: 'status', label: 'Status' },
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
        const response = await api.get(`/admin/students?user_id=${studentUserId}`);
        student.value = response.data;
        adminRemarks.value = student.value.admin_remarks || '';
    } catch (error) {
        console.error('Failed to fetch student profile:', error);
    }
});

const updateStatus = async (newStatus) => {
    isUpdating.value = true;
    try {
        await api.put(`/admin/studentProfile/${studentUserId}/status`, {
            status: newStatus,
            admin_remarks: adminRemarks.value
        });

        student.value.status = newStatus;
        student.value.admin_remarks = adminRemarks.value;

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
    <div v-if="student">
        <h1>Student Profile</h1>

        <div v-for="field in studentFields" :key="field.key">
            <p>
                <strong>{{ field.label }}:</strong> {{ displayValue(student[field.key]) }}
            </p>
        </div>

        <div>
            <label for="remarks">Admin Remarks:</label>
            <br>
            <textarea id="remarks" v-model="adminRemarks" rows="4" cols="50" placeholder="Enter remarks for revision or blacklisting..."></textarea>
        </div>

        <br>

        <button
            :disabled="isUpdating || student.status === 'verified'"
            @click="updateStatus('verified')"
        >
            Verify
        </button>

        <button
            :disabled="isUpdating || student.status === 'revision_requested'"
            @click="updateStatus('revision_requested')"
        >
            Request Revision
        </button>

        <button
            :disabled="isUpdating || student.status === 'blacklisted'"
            @click="updateStatus('blacklisted')"
        >
            Blacklist
        </button>
    </div>
    <div v-else>
        <p>Loading student profile...</p>
    </div>
</template>