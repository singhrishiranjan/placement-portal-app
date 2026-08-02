<script setup>
import { ref, onMounted } from 'vue';   
import { useRoute } from 'vue-router'
import api from '@/api';

const route = useRoute();
const studentUserId = route.params.user_id;
const student = ref(null);

const adminRemarks = ref('');
const isUpdating = ref(false);

onMounted(async () => {
    try {
        const response = await api.get(`/admin/students?user_id=${studentUserId}`);
        student.value = response.data;
        adminRemarks.value = student.value.admin_remarks;
    } catch (error) {
        console.error('Failed to fetch student profile:', error);
    }
});

const updateStatus = async (newStatus) => {
    isUpdating.value = true;
    try {
        const response = await api.put(`/admin/studentProfile/${studentUserId}/status`, {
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
        <p><strong>User Id:</strong> {{ student.user_id }}</p>
        <p><strong>Student Id:</strong> {{ student.student_id }}</p>
        <p><strong>Enrollment Number:</strong> {{ student.enrollment_no }}</p>
        <p><strong>Username:</strong> {{ student.username }}</p>
        <p><strong>Full Name:</strong> {{ student.full_name }}</p>
        <p><strong>Department:</strong> {{ student.department }}</p>
        <p><strong>CGPA:</strong> {{ student.cgpa }}</p>
        <p><strong>Graduation Year:</strong> {{ student.graduation_year }}</p>
        <p><strong>Resume File Path:</strong> {{ student.resume_file_path }}</p>
        <p><strong>Status:</strong> {{ student.status }}</p>
        
        
        <div>
            <label for="remarks">Admin Remarks:</label>
            <br>
            <textarea id="remarks" v-model="adminRemarks" rows="4" cols="50" placeholder="Enter remarks for revision or blacklisting..."></textarea>
        </div>

        <br>

        <button 
            :disabled="isUpdating || student.status === 'verified'" 
            @click="updateStatus('verified')">
            Verify
        </button>
        
        <button 
            :disabled="isUpdating || student.status === 'revision_requested'" 
            @click="updateStatus('revision_requested')">
            Request Revision
        </button>
        
        <button 
            :disabled="isUpdating || student.status === 'blacklisted'" 
            @click="updateStatus('blacklisted')">
            Blacklist
        </button>
        
    </div>
    <div v-else>
        <p>Loading student profile...</p>
    </div>
</template>