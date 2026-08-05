<script setup>

import { ref } from 'vue';

const reportDate = ref(new Date().toISOString().slice(0,10));

const downloadReport = async () => {
    try {
        const to = reportDate.value;
        const resp = await api.get('/admin/report', { params: { to }, responseType: 'blob' });
        const url = window.URL.createObjectURL(new Blob([resp.data]));
        const link = document.createElement('a');
        const disposition = resp.headers['content-disposition'] || '';
        let filename = `report_${to}.csv`;
        const fnameMatch = disposition.match(/filename=(.+)$/);
        if (fnameMatch) filename = fnameMatch[1].replace(/"/g, '');
        link.href = url;
        link.setAttribute('download', filename);
        document.body.appendChild(link);
        link.click();
        link.remove();
    } catch (error) {
        console.error('Failed to download report', error);
        alert('Failed to download report');
    }
}

const emailReport = async () => {
    try {
        const to = reportDate.value;
        await api.get('/admin/report', { params: { to, send: true }, responseType: 'arraybuffer' });
        alert('Report emailed to admin.');
    } catch (error) {
        console.error('Failed to email report', error);
        alert('Failed to send email');
    }
}
</script>


<template>
    <div>
        <div>
            <label for="reportDate">Report to:</label>
            <input id="reportDate" type="date" v-model="reportDate" />
            <button @click="downloadReport">Download Report</button>
            <button @click="emailReport">Email Report</button>
        </div>


    </div>

</template>