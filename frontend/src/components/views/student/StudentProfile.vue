<script setup>
import { onMounted, ref } from 'vue';
import api from '@/api';

const student = ref(null);
const maxResumeSizeBytes = 2 * 1024 * 1024;

const fetchStudentProfile = async () => {
    try {
        const response = await api.get('/student/details');
        student.value = response.data;
    } catch (error) {
        console.error('Error fetching student profile:', error);
    }
};

const file = ref(null);

const handleFileChange = (event) => {
  file.value = event.target.files[0]
}

const uploadResume = async () => {
  if (!file.value) {
    alert('Please select a file first.');
    return;
  }

  if (file.value.size > maxResumeSizeBytes) {
    alert('Resume is too large. Please upload a file smaller than 2 MB.');
    return;
  }

  const formData = new FormData();
  formData.append('file', file.value);

  try {
    const response = await api.post('/files/resume/upload', formData)
    alert(response.data?.message || 'Resume uploaded successfully.')
    file.value = null
  } catch (error) {
    const message = error?.response?.data?.message || 'Resume upload failed. Please try again.'
    alert(message)
    console.error('Upload failed:', error?.response?.data || error)
  }
}

onMounted(() => {
    fetchStudentProfile();
});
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
        <p><strong>Resume File Path:</strong> {{ student.resume_file_path || "Not Uploaded"}}</p>
        <p><strong>Current Status:</strong> {{ student.status }}</p>
        <p><strong>Admin Remarks:</strong> {{ student.admin_remarks }}</p>

        <div>
            <!-- Button to upload resume -->
             <input type="file" accept=".pdf,.docx" @change="handleFileChange" />
             <button @click="uploadResume">Upload Resume</button>
        </div>
        

    </div>

    <div v-else>
        <p>Loading student profile...</p>
    </div>
</template>