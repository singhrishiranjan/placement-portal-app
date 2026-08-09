<script setup>
import { computed, onMounted, ref } from 'vue';
import api from '@/api';

const getDefaultFromDate = () => {
    const now = new Date();
    return new Date(now.getFullYear(), now.getMonth(), 1).toISOString().slice(0, 10);
};

const getDefaultToDate = () => new Date().toISOString().slice(0, 10);
const todayIso = getDefaultToDate();

const reportFrom = ref(getDefaultFromDate());
const reportTo = ref(getDefaultToDate());
const reportHtml = ref('');
const isLoading = ref(false);
const errorMessage = ref('');

const dateRangeError = computed(() => {
    if (!reportFrom.value || !reportTo.value) {
        return 'Please select both from and to dates.';
    }

    if (reportTo.value > todayIso) {
        return 'To date cannot be later than today.';
    }

    if (reportFrom.value > reportTo.value) {
        return 'From date cannot be later than to date.';
    }

    return '';
});

const validateDateRange = () => {
    if (dateRangeError.value) {
        errorMessage.value = dateRangeError.value;
        return false;
    }

    return true;
};

const loadReport = async () => {
    if (!validateDateRange()) return;

    isLoading.value = true;
    errorMessage.value = '';

    try {
        const response = await api.get('/admin/report', {
            params: { from: reportFrom.value, to: reportTo.value },
            responseType: 'text',
        });
        reportHtml.value = response.data || '<p>No report content available.</p>';
    } catch (error) {
        console.error('Failed to load report', error);
        errorMessage.value = 'Failed to load report.';
    } finally {
        isLoading.value = false;
    }
};

const downloadReport = async () => {
    if (!validateDateRange()) return;

    try {
        const response = await api.get('/admin/report', {
            params: { from: reportFrom.value, to: reportTo.value, download: true },
            responseType: 'blob',
        });

        const url = window.URL.createObjectURL(new Blob([response.data], { type: 'text/html' }));
        const link = document.createElement('a');
        const disposition = response.headers['content-disposition'] || '';
        let filename = `report_${reportTo.value}.html`;
        const fnameMatch = disposition.match(/filename=(.+)$/);

        if (fnameMatch) filename = fnameMatch[1].replace(/"/g, '');

        link.href = url;
        link.setAttribute('download', filename);
        document.body.appendChild(link);
        link.click();
        link.remove();
        window.URL.revokeObjectURL(url);
    } catch (error) {
        console.error('Failed to download report', error);
        alert('Failed to download report');
    }
};

const emailReport = async () => {
    if (!validateDateRange()) return;

    try {
        await api.get('/admin/report', {
            params: { from: reportFrom.value, to: reportTo.value, send: true },
            responseType: 'text',
        });
        alert('Report emailed to admin.');
    } catch (error) {
        console.error('Failed to email report', error);
        alert('Failed to send email');
    }
};

onMounted(() => {
    loadReport();
});
</script>

<template>
    <div class="report-page">
        <div class="card shadow-sm border-0">
            <div class="card-body">
                <div class="d-flex flex-column flex-lg-row align-items-lg-end gap-3">
                    <div>
                        <label for="reportFrom" class="form-label fw-bold">From</label>
                        <input id="reportFrom" type="date" class="form-control" v-model="reportFrom" :max="reportTo || undefined" />
                    </div>
                    <div>
                        <label for="reportTo" class="form-label fw-bold">To</label>
                        <input id="reportTo" type="date" class="form-control" v-model="reportTo" :min="reportFrom || undefined" :max="todayIso" />
                    </div>
                    <div class="d-flex gap-2">
                        <button class="btn btn-outline-primary" @click="loadReport" :disabled="isLoading || !!dateRangeError">Refresh</button>
                        <button class="btn btn-success" @click="downloadReport" :disabled="isLoading || !!dateRangeError">Download HTML</button>
                        <button class="btn btn-dark" @click="emailReport" :disabled="isLoading || !!dateRangeError">Email Report</button>
                    </div>
                </div>

                <div v-if="dateRangeError" class="alert alert-warning mt-3 mb-0">{{ dateRangeError }}</div>

                <div class="mt-4 text-muted small">The report defaults to the current month through today.</div>

                <div v-if="isLoading" class="mt-4">Loading report...</div>
                <div v-else-if="errorMessage" class="alert alert-danger mt-4">{{ errorMessage }}</div>
                <div v-else class="report-preview mt-4">
                    <iframe :srcdoc="reportHtml" class="report-frame"></iframe>
                </div>
            </div>
        </div>
    </div>
</template>

<style scoped>
.report-page {
    width: 100%;
}

.report-frame {
    width: 100%;
    min-height: 700px;
    border: 1px solid #dee2e6;
    border-radius: 8px;
    background: #fff;
}
</style>