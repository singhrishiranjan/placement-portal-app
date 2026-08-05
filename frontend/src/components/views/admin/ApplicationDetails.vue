<script setup>
import { ref, onMounted } from 'vue';
import { useRoute } from 'vue-router';
import api from '@/api';

const route = useRoute();
const applicationId = route.params.application_id;

const application = ref(null);

const applicationFields = [
    { key: 'application_id', label: 'Application ID' },
    { key: 'student_id', label: 'Student ID' },
    { key: 'drive_id', label: 'Drive ID' },
    { key: 'applied_on', label: 'Applied On' },
    { key: 'selected_at', label: 'Selected At' }
    // Removed 'status' as it is displayed dynamically in the header
];

const displayValue = (value) => {
    if (value === null || value === undefined || value === '') {
        return 'Not set';
    }
    return value;
};

// Helper for status badge colors
const getStatusBadgeClass = (status) => {
    // Assuming standard application statuses (adjust if your backend uses different terms)
    switch (status?.toLowerCase()) {
        case 'selected': 
        case 'hired':
        case 'approved': 
            return 'bg-success';
        case 'pending': 
        case 'in_progress':
            return 'bg-warning text-dark';
        case 'rejected': 
            return 'bg-danger';
        default: 
            return 'bg-secondary';
    }
};

onMounted(async () => {
    try {
        const response = await api.get(`/admin/applications?application_id=${applicationId}`);
        application.value = response.data;
    } catch (error) {
        console.error('Failed to fetch application details:', error);
    }
});
</script>

<template>
    <div class="dashboard-content p-4">
        
        <!-- Loading State -->
        <div v-if="!application" class="d-flex justify-content-center align-items-center py-5">
            <div class="spinner-border text-warning" role="status">
                <span class="visually-hidden">Loading...</span>
            </div>
        </div>

        <!-- Main Content -->
        <div v-else class="row g-4 max-w-4xl mx-auto">
            
            <div class="col-12">
                <div class="card shadow bg-white border-0 border-start border-5 border-warning">
                    
                    <!-- Header -->
                    <div class="card-header bg-warning-subtle text-warning-emphasis fw-bold border-bottom-0 d-flex flex-wrap justify-content-between align-items-center py-3">
                        <span class="fs-5">Application Details</span>
                        <span :class="['badge fs-6', getStatusBadgeClass(application.status)]">
                            {{ application.status ? application.status.toUpperCase() : 'UNKNOWN' }}
                        </span>
                    </div>

                    <div class="card-body p-4">
                        
                        <!-- Application Information Grid -->
                        <div class="row row-cols-1 row-cols-md-2 g-4 mb-2">
                            <div v-for="field in applicationFields" :key="field.key" class="col">
                                <div class="text-muted small fw-semibold text-uppercase mb-1">{{ field.label }}</div>
                                <div class="fw-bold text-dark fs-6">{{ displayValue(application[field.key]) }}</div>
                            </div>
                        </div>

                    </div>
                </div>
            </div>

        </div>
    </div>
</template>

<style scoped>
.dashboard-content {
    min-height: 100%;
}
.max-w-4xl {
    max-width: 900px;
}
</style>