<script setup>
import api from '@/api';
import { ref, onMounted } from 'vue';


const application_history = ref([]);

const fetchApplicationHistory = async () => {
    try {
        const response = await api.get('/student/application-history');
        application_history.value = response.data;
    } catch (error) {
        console.error('Error fetching application history:', error);
    }
};

onMounted(() => {
    fetchApplicationHistory();
});

</script>




<template>
    <div v-if="application_history">
        <ul>
            <li v-for="history in application_history" :key="history.id">
                <p>Application ID: {{ history.application_id }}</p>
                <p>Company Name: {{ history.company_name }}</p>
                <p>Job Title: {{ history.job_title }}</p>
                <p>Old Status: {{ history.previous_status }}</p>
                <p>New Status: {{ history.new_status }}</p>
                <p>Changed At: {{ new Date(history.changed_at).toLocaleString() }}</p>
            </li>
        </ul>
    </div>
</template>