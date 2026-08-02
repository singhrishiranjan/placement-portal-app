<script setup>

import { onMounted, ref } from 'vue';
import api from '@/api';
import { useRouter } from 'vue-router';
import { useAuthStore } from '@/stores/auth';

const router = useRouter()
const authStore = useAuthStore()
const logout = async () => {
    try {
        authStore.logout();
        router.push('/login');
    } catch (error) {
        console.error('Logout failed:', error);
    }
};


const searchStudentQuery = ref('');
const searchStudentResult = ref([]);
const handleStudentSearch = async (event) => {
    searchStudentQuery.value = event.target.value.replace(/[^a-zA-Z ]/g, '');
    if(!searchStudentQuery.value.trim()) {
        searchStudentResult.value = [];
        return;
    }
    try {
        const response = await api.get('/admin/students?' + 'full_name=' + searchStudentQuery.value);
        searchStudentResult.value = response.data.results;

    } catch (error) {
        console.error('Search failed:', error);
    }
}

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

const searchCompanyQuery = ref('');
const searchCompanyResult = ref([]);
const handleCompanySearch = async (event) => {
    searchCompanyQuery.value = event.target.value.replace(/[^a-zA-Z ]/g, '');
    if(!searchCompanyQuery.value.trim()) {
        searchCompanyResult.value = [];
        return;
    }
    try {
        const response = await api.get('/admin/companies?' + 'company_name=' + searchCompanyQuery.value);
        searchCompanyResult.value = response.data.results;

    } catch (error) {
        console.error('Search failed:', error);
    }
}

const registeredStudents = ref([]);
const fetchRegisteredStudents = async () => {
    try {
        const response = await api.get('/admin/students?status=verified');
        registeredStudents.value = response.data.results;
    } catch (error) {
        console.error('Failed to fetch registered students:', error);
    }
}

const registeredCompanies = ref([]);
const fetchRegisteredCompanies = async () => {
    try {
        const response = await api.get('/admin/companies?status=approved');
        registeredCompanies.value = response.data.results;
    } catch (error) {
        console.error('Failed to fetch registered companies:', error);
    }
}

const unverifiedStudents = ref([]);
const fetchUnverifiedStudents = async () => {
    try {
        const response = await api.get('/admin/students?status=pending');
        unverifiedStudents.value = response.data.results;
    } catch (error) {
        console.error('Failed to fetch registered students:', error);
    }
}

const unapprovedCompanies = ref([]);
const fetchUnapprovedCompanies = async () => {
    try {
        const response = await api.get('/admin/companies?status=pending');
        unapprovedCompanies.value = response.data.results;
    } catch (error) {
        console.error('Failed to fetch registered companies:', error);
    }
}

const ongoingDrives = ref([]);
const fetchOngoingDrives = async () => {
    try {
        const response = await api.get('/admin/drives?status=ongoing');
        ongoingDrives.value = response.data.results;
    } catch (error) {
        console.error('Failed to fetch ongoing drives:', error);
    }
}

const pendingDrives = ref([]);
const fetchPendingDrives = async () => {
    try {
        const response = await api.get('/admin/drives?status=pending');
        pendingDrives.value = response.data.results;
    } catch (error) {
        console.error('Failed to fetch ongoing drives:', error);
    }
}

const pendingApplications = ref([]);
const fetchPendingApplications = async () => {
    try {
        const response = await api.get('/admin/applications?status=pending');
        pendingApplications.value = response.data.results;
    } catch (error) {
        console.error('Failed to fetch pending applications:', error);
    }
}

onMounted(() => {
    fetchRegisteredStudents();
    fetchRegisteredCompanies();
    fetchUnverifiedStudents();
    fetchUnapprovedCompanies();
    fetchOngoingDrives();
    fetchPendingDrives();
    fetchPendingApplications();
});


</script>


<template>
    <div>
        <button @click="logout">Logout</button>
        <div>
            <label for="reportDate">Report to:</label>
            <input id="reportDate" type="date" v-model="reportDate" />
            <button @click="downloadReport">Download Report</button>
            <button @click="emailReport">Email Report</button>
        </div>
    </div>
    <div><h1>Admin Dashboard</h1></div>
    <div>
        <input type="text" @input="handleStudentSearch" name="searchStudent" placeholder="Search Student" />
        <div>
            <ul>
                <li v-for="result in searchStudentResult" :key="result.user_id">
                    <router-link :to="`/admin/StudentProfile/${result.user_id}`">
                        {{ result.username }} - {{  result.full_name }} - {{ result.enrollment_no }}
                    </router-link>
                </li>
            </ul>
        </div>
    </div>
    <div>
        <input type="text" @input="handleCompanySearch" name="searchCompany" placeholder="Search Company" />
        <div>
            <ul>
                <li v-for="result in searchCompanyResult" :key="result.user_id">
                    <router-link :to="`/admin/CompanyProfile/${result.user_id}`">
                        {{ result.username }} - {{  result.company_name }}
                    </router-link> 
                </li>
                </ul>
        </div>
    </div>

    <div>
        <h2>Registered Students</h2>
        <ol>
            <li v-for="student in registeredStudents" :key="student.user_id">
                {{ student.username }} - {{  student.full_name }} - {{ student.enrollment_no }}
                <router-link :to="`/admin/StudentProfile/${student.user_id}`">
                    <button>View</button>
                </router-link>
            </li>
        </ol>
    </div>

    <div>
        <h2>Registered Companies</h2>
        <ol>
            <li v-for="company in registeredCompanies" :key="company.user_id">
                {{ company.username }} - {{  company.company_name }}
                <router-link :to="`/admin/CompanyProfile/${company.user_id}`">
                    <button>View</button>
                </router-link>
            </li>
        </ol>
    </div>

    <div>
        <h2>Student Applications</h2>
        <ol>
            <li v-for="student in unverifiedStudents" :key="student.user_id">
                {{ student.username }} - {{  student.full_name }} - {{ student.enrollment_no }}
                <router-link :to="`/admin/StudentProfile/${student.user_id}`">
                    <button>Verify</button>
                </router-link>
            </li>
        </ol>
    </div>

    <div>
        <h2>Company Applications</h2>
        <ol>
            <li v-for="company in unapprovedCompanies" :key="company.user_id">
                {{ company.username }} - {{  company.company_name }}
                <router-link :to="`/admin/CompanyProfile/${company.user_id}`">
                    <button>Approve</button>
                </router-link>
            </li>
        </ol>
    </div>

    <div>
        <h2>
            Ongoing Drives
        </h2>
        <ol>
            <li v-for="drive in ongoingDrives" :key="drive.drive_id">
                {{ drive.job_title }} - {{  drive.company_name }}
                <router-link :to="`/admin/DriveProfile/${drive.drive_id}`">
                    <button>View</button>
                </router-link>
    
            </li>
        </ol>
    </div>

    <div>
        <h2>
            Pending Drives
        </h2>
        <ol>
            <li v-for="drive in pendingDrives" :key="drive.drive_id">
                {{ drive.job_title }} - {{  drive.company_name }}
                <router-link :to="`/admin/DriveProfile/${drive.drive_id}`">
                    <button>View</button>
                </router-link>
    
            </li>
        </ol>
    </div>

    <div>
        <h2>
            Pending Applications
        </h2>
        <ol>
            <li v-for="application in pendingApplications" :key="application.application_id">
                Application ID: {{ application.application_id }} - Student User ID: {{ application.student_user_id }} - Drive ID: {{ application.drive_id }}
                <router-link :to="`/admin/ApplicationProfile/${application.application_id}`">
                    <button>View</button>
                </router-link>
    
            </li>
        </ol>
    </div>

</template>