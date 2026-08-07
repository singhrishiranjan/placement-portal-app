<script setup>
import api from '@/api';
import { ref, onMounted } from 'vue';

const application_history = ref([]);
const isLoading = ref(true);
const isExporting = ref(false);
const exportMessage = ref('');
const EXPORT_POLL_INTERVAL_MS = 1500;

const fetchApplicationHistory = async () => {
    try {
        isLoading.value = true;
        const response = await api.get('/student/application-history');
        application_history.value = response.data;
    } catch (error) {
        console.error('Error fetching application history:', error);
    } finally {
        isLoading.value = false;
    }
};

const downloadFile = async (url, fallbackFilename) => {
    const response = await api.get(url, { responseType: 'blob' });
    const blobUrl = window.URL.createObjectURL(new Blob([response.data]));
    const link = document.createElement('a');
    const disposition = response.headers['content-disposition'] || '';
    let filename = fallbackFilename;
    const fnameMatch = disposition.match(/filename=(.+)$/);
    if (fnameMatch) filename = fnameMatch[1].replace(/"/g, '');
    link.href = blobUrl;
    link.setAttribute('download', filename);
    document.body.appendChild(link);
    link.click();
    link.remove();
    window.URL.revokeObjectURL(blobUrl);
};

const waitForExportAndDownload = async (taskId) => {
    while (true) {
        const response = await api.get(`/student/application-history/export/${taskId}`);
        const { state, ready, download_url: downloadUrl, filename, error } = response.data;

        if (state === 'FAILURE') {
            throw new Error(error || 'Failed to generate the application history export.');
        }

        if (ready && downloadUrl) {
            await downloadFile(downloadUrl, filename || 'application_history.csv');
            return;
        }

        exportMessage.value = 'Export is still processing. This page will update when it is ready.';
        await new Promise((resolve) => setTimeout(resolve, EXPORT_POLL_INTERVAL_MS));
    }
};

const downloadApplicationHistory = async () => {
    if (isExporting.value) return;

    try {
        isExporting.value = true;
        exportMessage.value = 'Preparing your export...';
        const response = await api.post('/student/application-history/export');
        const taskId = response.data.task_id;
        exportMessage.value = 'Export queued. Checking progress...';
        await waitForExportAndDownload(taskId);
        alert('Application history export is ready and your download has started.');
    } catch (error) {
        console.error('Error starting export:', error);
        alert(error.response?.data?.message || error.message || 'Failed to start export.');
    } finally {
        isExporting.value = false;
        exportMessage.value = '';
    }
};

const getStatusBadgeClass = (status) => {
    const s = normalizeStatus(status);
    if (s === 'selected') return 'status-badge status-selected';
    if (s === 'rejected') return 'status-badge status-rejected';
    if (s === 'shortlisted') return 'status-badge status-shortlisted';
    if (s === 'waiting') return 'status-badge status-waiting';
    if (s === 'applied') return 'status-badge status-applied';
    return 'status-badge status-unknown';
};

const normalizeStatus = (status) => {
    if (!status) return null;
    return String(status).trim().toLowerCase();
};

const STATUS_LABELS = {
    applied: 'Applied',
    shortlisted: 'Shortlisted',
    rejected: 'Rejected',
    selected: 'Selected',
    waiting: 'Waiting'
};

const formatStatus = (status) => {
    const normalized = normalizeStatus(status);
    if (!normalized) return 'Unknown';
    return STATUS_LABELS[normalized] || normalized.charAt(0).toUpperCase() + normalized.slice(1);
};

const formatDateTime = (value) => {
    if (!value) return 'N/A';
    const date = new Date(value);
    if (Number.isNaN(date.getTime())) return 'N/A';
    return date.toLocaleString();
};

const getStatusChangeSummary = (previous, next) => {
    if (!previous && next === 'applied') {
        return { type: 'submission', text: 'You submitted a new application for this drive.' };
    }

    if (previous && previous !== 'applied' && next === 'applied') {
        return { type: 'reset', text: 'The company reset your application to Applied for another review cycle.' };
    }

    if (previous === 'applied' && next === 'shortlisted') {
        return { type: 'progress', text: 'Your profile passed initial screening and was shortlisted.' };
    }

    if (previous === 'shortlisted' && next === 'waiting') {
        return { type: 'hold', text: 'Your application is under further consideration.' };
    }

    if (next === 'selected') {
        return { type: 'selected', text: 'Congratulations! You were marked as Selected for this role.' };
    }

    if (next === 'rejected') {
        return { type: 'rejected', text: 'The company has closed your application as Rejected.' };
    }

    if (previous && next && previous === next) {
        return { type: 'neutral', text: `Status remains ${formatStatus(next)}.` };
    }

    if (previous && next) {
        return {
            type: 'neutral',
            text: `Status changed from ${formatStatus(previous)} to ${formatStatus(next)}.`
        };
    }

    if (next) {
        return { type: 'neutral', text: `Application status is now ${formatStatus(next)}.` };
    }

    return { type: 'neutral', text: 'Status was updated.' };
};

const getStatusChangeClass = (type) => {
    const classMap = {
        submission: 'change-submission',
        reset: 'change-reset',
        progress: 'change-progress',
        hold: 'change-hold',
        selected: 'change-selected',
        rejected: 'change-rejected',
        neutral: 'change-neutral'
    };
    return classMap[type] || 'change-neutral';
};

const getTransitionLines = (history) => {
    const previous = normalizeStatus(history.previous_status);
    const next = normalizeStatus(history.new_status);
    const summary = getStatusChangeSummary(previous, next);

    return [
        { text: summary.text, type: summary.type },
        { text: `Company: ${history.company_name || 'N/A'}`, type: 'meta' },
        { text: `Role: ${history.job_title || 'N/A'}`, type: 'meta' },
        { text: `Updated on: ${formatDateTime(history.changed_at)}`, type: 'meta' }
    ];
};

onMounted(() => {
    fetchApplicationHistory();
});
</script>

<template>
    <div class="dashboard-content p-4">
        <div class="d-flex flex-wrap justify-content-center align-items-center gap-3 mb-4">
            <button
                class="btn btn-warning fw-semibold export-btn"
                :disabled="isExporting"
                @click="downloadApplicationHistory"
            >
                {{ isExporting ? 'Preparing Export...' : 'Download History CSV' }}
            </button>
        </div>

        <div v-if="exportMessage" class="alert alert-info py-2 px-3 mb-4 export-message" role="alert">
            {{ exportMessage }}
        </div>
        
        <!-- Loading State -->
        <div v-if="isLoading" class="d-flex justify-content-center align-items-center py-5">
            <div class="spinner-border text-warning" role="status">
                <span class="visually-hidden">Loading...</span>
            </div>
        </div>

        <!-- Empty State -->
        <div v-else-if="application_history.length === 0" class="text-center text-muted py-5">
            <p class="fs-5">No application history found.</p>
        </div>

        <!-- Main Content -->
        <div v-else class="row g-4 max-w-4xl mx-auto">
            
            <div v-for="history in application_history" :key="history.id" class="col-12">
                <div class="card shadow-sm bg-white border-0 border-start border-5 border-warning">
                    
                    <!-- Header -->
                    <div class="card-header bg-warning-subtle text-warning-emphasis fw-bold border-bottom-0 d-flex flex-wrap justify-content-between align-items-center py-3">
                        <span class="fs-5">Application ID: #{{ history.application_id }}</span>
                        <span :class="['badge fs-6', getStatusBadgeClass(history.new_status)]">
                            {{ history.new_status ? history.new_status.toUpperCase() : 'UNKNOWN' }}
                        </span>
                    </div>

                    <div class="card-body p-4">
                        
                        <!-- Conditional status change summary lines -->
                        <div class="change-lines">
                            <div
                                v-for="(line, idx) in getTransitionLines(history)"
                                :key="`${history.id}-line-${idx}`"
                                :class="['change-line-item', line.type === 'meta' ? 'change-meta' : getStatusChangeClass(line.type)]"
                            >
                                <span v-if="line.type === 'meta'" class="meta-icon">•</span>
                                {{ line.text }}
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
.export-btn {
    min-width: 220px;
}
.export-message {
    max-width: 900px;
}
.max-w-4xl {
    max-width: 900px;
}
.change-lines {
    display: flex;
    flex-direction: column;
    gap: 0.6rem;
}

/* Base style for all line items */
.change-line-item {
    padding: 0.75rem 1rem;
    border-radius: 0.5rem;
    font-weight: 500;
    line-height: 1.4;
    border-left: 4px solid transparent;
    transition: all 0.2s ease-in-out;
}

/* 
 * Specific Styles for Status Changes 
 * Using modern, soft, accessible color pairings 
 */

/* Purple for new submissions */
.change-submission {
    background-color: #f3e8ff;
    border-left-color: #9333ea;
    color: #4c1d95;
}

/* Orange for resets/re-evaluations */
.change-reset {
    background-color: #ffedd5;
    border-left-color: #ea580c;
    color: #7c2d12;
}

/* Blue for progression/shortlisting */
.change-progress {
    background-color: #e0f2fe;
    border-left-color: #0284c7;
    color: #075985;
}

/* Cyan/Teal for hold/waiting */
.change-hold {
    background-color: #cffafe;
    border-left-color: #06b6d4;
    color: #164e63;
}

/* Green for success/selection */
.change-selected {
    background-color: #dcfce7;
    border-left-color: #16a34a;
    color: #14532d;
}

/* Red for rejection/closure */
.change-rejected {
    background-color: #fee2e2;
    border-left-color: #dc2626;
    color: #7f1d1d;
}

/* Gray for neutral/unknown transitions */
.change-neutral {
    background-color: #f1f5f9;
    border-left-color: #64748b;
    color: #334155;
}

/* 
 * Meta Information (Company, Role, Date)
 * Styled subtly so it doesn't distract from the main status update
 */
.change-meta {
    background-color: #f8f9fa;
    border-left-color: #dee2e6;
    color: #495057;
    font-size: 0.9rem;
    padding: 0.5rem 1rem;
    display: flex;
    align-items: center;
    gap: 0.5rem;
}
.meta-icon {
    color: #adb5bd;
    font-size: 1.2rem;
    line-height: 0;
}

/* 
 * Header Badges 
 */
.status-badge {
    font-weight: 700;
    border: 2px solid transparent;
    padding: 0.45rem 0.75rem;
    letter-spacing: 0.5px;
    border-radius: 0.375rem;
}

.status-applied {
    background-color: #f3e8ff;
    color: #6b21a8;
    border-color: #d8b4fe;
}

.status-shortlisted {
    background-color: #e0f2fe;
    color: #0369a1;
    border-color: #bae6fd;
}

.status-waiting {
    background-color: #f1f5f9;
    color: #334155;
    border-color: #cbd5e1;
}

.status-selected {
    background-color: #dcfce7;
    color: #15803d;
    border-color: #86efac;
}

.status-rejected {
    background-color: #fee2e2;
    color: #b91c1c;
    border-color: #fca5a5;
}

.status-unknown {
    background-color: #fef9c3;
    color: #854d0e;
    border-color: #fde047;
}
</style>