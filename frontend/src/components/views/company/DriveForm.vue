<script setup>
import { ref } from 'vue';
import api from '@/api'; 

const form = ref({
    job_title: '',
    job_description: '',
    eligibility_criteria: '',
    application_deadline: ''
});

const submitForm = async () => {
    try {
        const response = await api.post('company/create_drive', form.value);
        window.alert('Placement drive created successfully.');
        form.value = {
            job_title: '',
            job_description: '',
            eligibility_criteria: '',
            application_deadline: ''
        };
    } catch (error) {
        window.alert('Error creating placement drive.');
    }
};


</script>


<template>

<div>
    <!-- Form for submitting details to create a placement drive -->
     <form @submit.prevent="submitForm">
        <div>
            <label for="job_title">Job Title:</label>
            <input type="text" id="job_title" v-model="form.job_title" required />
        </div>

        <div>
            <label for="job_description">Job Description:</label>
            <textarea id="job_description" v-model="form.job_description" required></textarea>
        </div>

        <div>
            <label for="eligibility_criteria">Eligibility Criteria:</label>
            <input type="text" id="eligibility_criteria" v-model="form.eligibility_criteria" />
        </div>

        <div>
            <label for="application_deadline">Application Deadline:</label>
            <input type="date" id="application_deadline" v-model="form.application_deadline" required />
        </div>

        <button type="submit">Create Placement Drive</button>
    </form>
</div>

    
</template>