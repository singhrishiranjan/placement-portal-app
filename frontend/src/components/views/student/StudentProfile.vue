<script setup>
import { onMounted, ref } from 'vue';
import api from '@/api';

const student = ref(null);
const isEditing = ref(false);
const isSaving = ref(false);
const message = ref('');
const maxResumeSizeBytes = 2 * 1024 * 1024;

const form = ref({
    enrollment_no: '',
    full_name: '',
    email: '',
    department: '',
    cgpa: '',
    graduation_year: '',
});

const studentFields = [
    { key: 'user_id', label: 'User ID' },
    { key: 'student_id', label: 'Student ID' },
    { key: 'enrollment_no', label: 'Enrollment Number' },
    { key: 'username', label: 'Username' },
    { key: 'full_name', label: 'Full Name' },
    { key: 'email', label: 'Email' },
    { key: 'department', label: 'Department' },
    { key: 'cgpa', label: 'CGPA' },
    { key: 'graduation_year', label: 'Graduation Year' },
    { key: 'resume_file_path', label: 'Resume File Path' },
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
        enrollment_no: student.value?.enrollment_no || '',
        full_name: student.value?.full_name || '',
        email: student.value?.email || '',
        department: student.value?.department || '',
        cgpa: student.value?.cgpa ?? '',
        graduation_year: student.value?.graduation_year ?? '',
    };
};

const fetchStudentProfile = async () => {
    try {
        const response = await api.get('/student/details');
        student.value = response.data;
        resetForm();
    } catch (error) {
        console.error('Error fetching student profile:', error);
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
        const response = await api.put('/student/details', form.value);
        message.value = response.data?.message || 'Profile update submitted for review.';
        await fetchStudentProfile();
        isEditing.value = false;
    } catch (error) {
        message.value = error?.response?.data?.message || 'Failed to update profile.';
        console.error('Profile update failed:', error?.response?.data || error);
    } finally {
        isSaving.value = false;
    }
};

const file = ref(null);

const handleFileChange = (event) => {
    file.value = event.target.files[0];
};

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
        const response = await api.post('/files/resume/upload', formData);
        alert(response.data?.message || 'Resume uploaded successfully.');
        file.value = null;
        await fetchStudentProfile();
    } catch (error) {
        const messageText = error?.response?.data?.message || 'Resume upload failed. Please try again.';
        alert(messageText);
        console.error('Upload failed:', error?.response?.data || error);
    }
};

onMounted(() => {
    fetchStudentProfile();
});
</script>

<template>
    <div v-if="student">
        <h1>Student Profile</h1>

        <p v-if="message" class="message">{{ message }}</p>

        <div v-if="!isEditing">
            <div v-for="field in studentFields" :key="field.key">
                <p>
                    <strong>{{ field.label }}:</strong> {{ displayValue(student[field.key]) }}
                </p>
            </div>

            <div class="actions">
                <button @click="startEditing">Edit Profile</button>
            </div>
        </div>

        <form v-else @submit.prevent="saveProfile" class="edit-form">
            <div>
                <label for="enrollment_no">Enrollment Number</label>
                <input id="enrollment_no" v-model="form.enrollment_no" type="text" />
            </div>

            <div>
                <label for="full_name">Full Name</label>
                <input id="full_name" v-model="form.full_name" type="text" />
            </div>

            <div>
                <label for="email">Email</label>
                <input id="email" v-model="form.email" type="email" />
            </div>

            <div>
                <label for="department">Department</label>
                <input id="department" v-model="form.department" type="text" />
            </div>

            <div>
                <label for="cgpa">CGPA</label>
                <input id="cgpa" v-model="form.cgpa" type="number" step="0.01" />
            </div>

            <div>
                <label for="graduation_year">Graduation Year</label>
                <input id="graduation_year" v-model="form.graduation_year" type="number" />
            </div>

            <div class="actions">
                <button type="submit" :disabled="isSaving">{{ isSaving ? 'Saving...' : 'Save Changes' }}</button>
                <button type="button" @click="cancelEditing">Cancel</button>
            </div>
        </form>

        <div class="upload-section">
            <input type="file" accept=".pdf,.docx" @change="handleFileChange" />
            <button @click="uploadResume">Upload Resume</button>
        </div>
    </div>

    <div v-else>
        <p>Loading student profile...</p>
    </div>
</template>

