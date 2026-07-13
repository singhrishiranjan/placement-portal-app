<script setup>
import { onMounted, ref } from 'vue';
import api from '@/api';

const student = ref(null);

const fetchStudentProfile = async () => {
    try {
        const response = await api.get('/student/details');
        student.value = response.data;
    } catch (error) {
        console.error('Error fetching student profile:', error);
    }
};

onMounted(() => {
    fetchStudentProfile();
});
</script>

<template>
    <div v-if="student">
        <h1>Student Profile</h1>
        <p><strong>User Id:</strong> {{ student.user_id }}</p>
        <p><strong>Student Id:</strong> {{ student.student_id }}</p>
        <p><strong>Username:</strong> {{ student.username }}</p>
        <p><strong>Full Name:</strong> {{ student.full_name }}</p>
        <p><strong>Department:</strong> {{ student.department }}</p>
        <p><strong>CGPA:</strong> {{ student.cgpa }}</p>
        <p><strong>Graduation Year:</strong> {{ student.graduation_year }}</p>
        <p><strong>Resume File Path:</strong> {{ student.resume_file_path }}</p>
        <p><strong>Current Status:</strong> {{ student.status }}</p>
        <p><strong>Admin Remarks:</strong> {{ student.admin_remarks }}</p>
    </div>

    <div v-else>
        <p>Loading student profile...</p>
    </div>
</template>