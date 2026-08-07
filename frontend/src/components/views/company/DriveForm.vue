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
    <div class="dashboard-content p-4">
        
        <!-- Main Content -->
        <div class="row g-4 max-w-4xl mx-auto">
            
            <!-- Create Drive Card -->
            <div class="col-12">
                <div class="card shadow bg-white border-0 border-start border-5 border-warning">
                    
                    <!-- Header -->
                    <div class="card-header bg-warning-subtle text-warning-emphasis fw-bold border-bottom-0 py-3">
                        <span class="fs-5">Create Placement Drive</span>
                    </div>

                    <div class="card-body p-4">
                        <form @submit.prevent="submitForm">
                            
                            <!-- Form Grid -->
                            <div class="row g-4 mb-5">
                                
                                <!-- Job Title -->
                                <div class="col-12 col-md-6">
                                    <label for="job_title" class="form-label text-muted small fw-semibold text-uppercase mb-1">Job Title</label>
                                    <input 
                                        type="text" 
                                        id="job_title" 
                                        class="form-control" 
                                        v-model="form.job_title" 
                                        placeholder="e.g. Software Engineer"
                                        required 
                                    />
                                </div>

                                <!-- Application Deadline -->
                                <div class="col-12 col-md-6">
                                    <label for="application_deadline" class="form-label text-muted small fw-semibold text-uppercase mb-1">Application Deadline</label>
                                    <input 
                                        type="date" 
                                        id="application_deadline" 
                                        class="form-control" 
                                        v-model="form.application_deadline" 
                                        required 
                                    />
                                </div>

                                <!-- Eligibility Criteria -->
                                <div class="col-12">
                                    <label for="eligibility_criteria" class="form-label text-muted small fw-semibold text-uppercase mb-1">Eligibility Criteria</label>
                                    <input 
                                        type="text" 
                                        id="eligibility_criteria" 
                                        class="form-control" 
                                        v-model="form.eligibility_criteria" 
                                        placeholder="e.g. Minimum 7.0 CGPA, No active backlogs"
                                    />
                                </div>

                                <!-- Job Description -->
                                <div class="col-12">
                                    <label for="job_description" class="form-label text-muted small fw-semibold text-uppercase mb-1">Job Description</label>
                                    <textarea 
                                        id="job_description" 
                                        class="form-control" 
                                        v-model="form.job_description" 
                                        rows="5"
                                        placeholder="Enter the detailed job description and requirements here..."
                                        required
                                    ></textarea>
                                </div>
                            </div>

                            <hr class="text-muted mb-4">

                            <!-- Form Actions -->
                            <div class="d-flex justify-content-end">
                                <!-- Changed to btn-warning with dark text for better contrast -->
                                <button type="submit" class="btn btn-warning px-5 text-dark fw-bold">
                                    Create Placement Drive
                                </button>
                            </div>

                        </form>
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

/* Updated focus effect to match the warning (yellow) theme */
.form-control:focus {
    border-color: #ffc107;
    box-shadow: 0 0 0 0.25rem rgba(255, 193, 7, 0.25);
}
</style>