<script setup>
import { useRouter, useRoute } from 'vue-router';
import { useAuthStore } from '@/stores/auth';
import { onMounted, onUnmounted, ref } from 'vue';
import api from '@/api';


const router = useRouter();
const route = useRoute();
const authStore = useAuthStore();

const companySearchContainer = ref(null);
const driveSearchContainer = ref(null);

const searchCompanyQuery = ref('');
const searchCompanyResult = ref([]);
const searchDriveQuery = ref('');
const searchDriveResult = ref([]);

const logout = async () => {
    try {
        await authStore.logout();
        router.replace('/login');
    } catch (error) {
        console.error('Logout failed:', error);
    }
};

const goBack = () => {
    router.back();
}

const handleCompanySearch = async (event) => {
  searchCompanyQuery.value = event.target.value.replace(/[^a-zA-Z ]/g, '');

  if (!searchCompanyQuery.value.trim()) {
    searchCompanyResult.value = [];
    return;
  }

  try {
    const response = await api.get(`/student/organisations?company_name=${encodeURIComponent(searchCompanyQuery.value)}&count=5`);
    searchCompanyResult.value = response.data;
  } catch (error) {
    console.error('Search failed:', error);
  }
}

const clearCompanySearch = () => {
  searchCompanyQuery.value = '';
  searchCompanyResult.value = [];
}

const handleDriveSearch = async (event) => {
  searchDriveQuery.value = event.target.value.replace(/[^a-zA-Z ]/g, '');

  if (!searchDriveQuery.value.trim()) {
    searchDriveResult.value = [];
    return;
  }

  try {
    const response = await api.get(`/student/drives?job_title=${encodeURIComponent(searchDriveQuery.value)}&count=5`);
    searchDriveResult.value = response.data;
  } catch (error) {
    console.error('Search failed:', error);
  }
}

const clearDriveSearch = () => {
  searchDriveQuery.value = '';
  searchDriveResult.value = [];
}

const handleClickOutside = (event) => {
  if (companySearchContainer.value && !companySearchContainer.value.contains(event.target)) {
    searchCompanyResult.value = [];
  }

  if (driveSearchContainer.value && !driveSearchContainer.value.contains(event.target)) {
    searchDriveResult.value = [];
  }
}

onMounted(() => {
  document.addEventListener('click', handleClickOutside);
});

onUnmounted(() => {
  document.removeEventListener('click', handleClickOutside);
});
</script>


<template>
  <div class="student-wrapper">
    <!-- Blue Navbar -->
    <nav class="navbar navbar-expand-lg navbar-dark bg-primary py-3">
      <div class="container-fluid d-flex flex-wrap">
        
        <!-- Left Side: Heading -->
        <router-link
            to="/student/dashboard"
            class="navbar-brand mb-2 mb-lg-0 btn btn-primary fw-bold text-white px-3 py-2"
        >
            Student Dashboard
        </router-link>

        <!-- Right Side: Items -->
        <div class="ms-auto w-100 d-lg-flex w-lg-auto">
          <div class="d-flex flex-column flex-lg-row align-items-lg-center gap-3 w-100">
            
            <!-- Profile Button -->
            <router-link :to="`/student/Profile`" class="text-decoration-none"><button class="btn btn-outline-light btn-sm w-100">Profile</button></router-link>

            <!-- History Button -->
            <router-link :to = "`/student/application-history`" class="text-decoration-none"><button class="btn btn-outline-light btn-sm w-100">History</button></router-link>

          <div class="search-container w-100" ref="companySearchContainer">
            <input 
              type="text" 
              class="form-control form-control-sm"
              :value="searchCompanyQuery" 
              @input="handleCompanySearch" 
              name="searchCompany" 
              placeholder="Search Company..." 
              autocomplete="off"
            />
                
            <div class="search-dropdown shadow" v-if="searchCompanyResult.length > 0">
              <ul class="list-unstyled mb-0">
                <li v-for="result in searchCompanyResult" :key="result.company_id">
                  <router-link 
                    :to="`/student/organisation/${result.company_id}`"
                    class="search-item d-block p-2 text-decoration-none"
                    @click="clearCompanySearch"
                  >
                    <div class="d-flex align-items-center">
                      <div class="text-dark fw-bold">{{ result.company_name }}</div>
                      <div v-if="result.status === 'approved'" class="ms-2">✅</div>
                    </div>
                    <div class="text-muted small">{{ result.hr_contact }}<span v-if="result.website"> • {{ result.website }}</span></div>
                  </router-link> 
                </li>
              </ul>
            </div>
          </div>

          <div class="search-container w-100" ref="driveSearchContainer">
            <input 
              type="text" 
              class="form-control form-control-sm"
              :value="searchDriveQuery" 
              @input="handleDriveSearch" 
              name="searchDrive" 
              placeholder="Search Drive..." 
              autocomplete="off"
            />
                
            <div class="search-dropdown shadow" v-if="searchDriveResult.length > 0">
              <ul class="list-unstyled mb-0">
                <li v-for="result in searchDriveResult" :key="result.drive_id">
                  <router-link 
                    :to="`/student/drive/${result.drive_id}`"
                    class="search-item d-block p-2 text-decoration-none"
                    @click="clearDriveSearch"
                  >
                    <div class="d-flex align-items-center">
                      <div class="text-dark fw-bold">{{ result.job_title }}</div>
                      <span v-if="result.status === 'ongoing'" class="badge bg-success ms-2" style="font-size: 0.6em;">Open</span>
                    </div>
                    <div class="text-muted small">{{ result.company_name }} • {{ result.application_deadline }}</div>
                  </router-link>
                </li>
              </ul>
            </div>
          </div>

            <!-- Logout Button -->
            <button @click="logout" class="btn btn-danger btn-sm w-100 w-lg-auto mt-2 mt-lg-0">
              Log Out
            </button>
            
          </div>
        </div>
      </div>
    </nav>

    <!-- Main Body -->
    <main class="container-fluid py-4 bg-white">
      <div class="row">
        <div class="col-12">
            <!-- Dynamic Back Button -->
            <div v-if="route.name !== 'student-dashboard'">
              <button @click="goBack" class="btn btn-light mb-3 shadow-sm border">
                ↩️ Back
              </button>
            </div>
            
            <!-- Router View -->
            <RouterView />
        </div>
      </div>
    </main>
  </div>
</template>

<style scoped>
.student-wrapper {
  min-height: 100vh;
  background-color: #f8f9fa;
}

/* Blue gradient or standard solid for bg-primary override if desired */
.bg-primary {
  background-color: #0d6efd !important; /* Standard Bootstrap Blue */
}

/* --- Search Overlay Styling --- */
.search-container {
  position: relative;
}

@media (min-width: 992px) {
  .search-container {
    width: 230px !important; 
  }
}

.search-dropdown {
  position: absolute;
  top: 100%;
  left: 0;
  right: 0;
  margin-top: 5px;
  background-color: #ffffff;
  border-radius: 6px;
  border: 1px solid rgba(0,0,0,0.1);
  max-height: 300px;
  overflow-y: auto;
  z-index: 1050;
}

.search-dropdown::-webkit-scrollbar {
  width: 6px;
}
.search-dropdown::-webkit-scrollbar-thumb {
  background: #ccc;
  border-radius: 4px;
}

.search-item {
  border-bottom: 1px solid #f1f1f1;
  transition: background-color 0.2s;
}

.search-item:last-child {
  border-bottom: none;
}

.search-item:hover {
  background-color: #f0f8ff; /* Light blue tint on hover */
}

@media (max-width: 991.98px) {
  .w-lg-auto {
    width: 100% !important;
  }
}
@media (min-width: 992px) {
  .w-lg-auto {
    width: auto !important;
  }
}
</style>