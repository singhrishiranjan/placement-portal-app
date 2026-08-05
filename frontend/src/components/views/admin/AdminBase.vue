<script setup>
import { ref, onMounted, onUnmounted } from 'vue';
import api from '@/api';
import { useRouter, useRoute } from 'vue-router';
import { useAuthStore } from '@/stores/auth';

const router = useRouter()
const authStore = useAuthStore()
const route = useRoute()

const logout = async () => {
    try {
    await authStore.logout();
    router.replace('/login');
    } catch (error) {
        console.error('Logout failed:', error);
    }
}

// --- Refs for the click-outside logic ---
const studentSearchContainer = ref(null);
const companySearchContainer = ref(null);

// --- Student Search ---
const searchStudentQuery = ref('');
const searchStudentResult = ref([]);

const handleStudentSearch = async (event) => {
    searchStudentQuery.value = event.target.value.replace(/[^a-zA-Z ]/g, '');
    
    if(!searchStudentQuery.value.trim()) {
        searchStudentResult.value = [];
        return;
    }
    try {
        const response = await api.get('/admin/students?full_name=' + searchStudentQuery.value);
        searchStudentResult.value = response.data.results;
    } catch (error) {
        console.error('Search failed:', error);
    }
}

const clearStudentSearch = () => {
    searchStudentQuery.value = '';
    searchStudentResult.value = [];
}

// --- Company Search ---
const searchCompanyQuery = ref('');
const searchCompanyResult = ref([]);

const handleCompanySearch = async (event) => {
    searchCompanyQuery.value = event.target.value.replace(/[^a-zA-Z ]/g, '');
    
    if(!searchCompanyQuery.value.trim()) {
        searchCompanyResult.value = [];
        return;
    }
    try {
        const response = await api.get('/admin/companies?company_name=' + searchCompanyQuery.value);
        searchCompanyResult.value = response.data.results;
    } catch (error) {
        console.error('Search failed:', error);
    }
}

const clearCompanySearch = () => {
    searchCompanyQuery.value = '';
    searchCompanyResult.value = [];
}

const handleClickOutside = (event) => {
    if (studentSearchContainer.value && !studentSearchContainer.value.contains(event.target)) {
        searchStudentResult.value = [];
    }
    
    if (companySearchContainer.value && !companySearchContainer.value.contains(event.target)) {
        searchCompanyResult.value = [];
    }
}

const goBack = () => {
    router.back();
}

onMounted(() => {
    document.addEventListener('click', handleClickOutside);
});

onUnmounted(() => {
    document.removeEventListener('click', handleClickOutside);
});
</script>

<template>
  <div class="admin-wrapper">
    <!-- Dark Navbar -->
    <nav class="navbar navbar-expand-lg navbar-dark bg-dark py-3">
      <div class="container-fluid d-flex flex-wrap">
        
        <!-- Left Side: Heading -->
        <router-link
            to="/admin/dashboard"
            class="navbar-brand mb-2 mb-lg-0 btn btn-dark fw-bold text-white px-3 py-2 rounded"
        >
            Admin Dashboard
        </router-link>

        <!-- Right Side: Items -->
        <div class="ms-auto w-100 d-lg-flex w-lg-auto">
          <div class="d-flex flex-column flex-lg-row align-items-lg-center gap-3 w-100">
            
            <!-- Report Button -->
            <router-link :to="`/admin/report`" class="text-decoration-none">
              <button class="btn btn-outline-light btn-sm w-100">
                Report
              </button>
            </router-link>
            
            <!-- Search Bar 1: Student (Added ref here) -->
            <div class="search-container w-100" ref="studentSearchContainer">
                <input 
                  type="text" 
                  class="form-control form-control-sm"
                  :value="searchStudentQuery" 
                  @input="handleStudentSearch" 
                  name="searchStudent" 
                  placeholder="Search Student..." 
                  autocomplete="off"
                />
                
                <!-- Student Search Overlay -->
                <div class="search-dropdown shadow" v-if="searchStudentResult.length > 0">
                    <ul class="list-unstyled mb-0">
                        <li v-for="result in searchStudentResult" :key="result.user_id">
                            <router-link 
                              :to="`/admin/StudentProfile/${result.user_id}`"
                              class="search-item d-block p-2 text-decoration-none"
                              @click="clearStudentSearch"
                            >
                                <div class="d-flex align-items-center">
                                    <div class="text-dark fw-bold">{{ result.username }}</div>
                                    <div v-if="result.status === 'verified'" class="ms-2">✅</div>
                                </div>
                                
                                <div class="text-muted small">{{ result.full_name }} • {{ result.enrollment_no }}</div>
                            </router-link>
                        </li>
                    </ul>
                </div>
            </div>

            <!-- Search Bar 2: Company (Added ref here) -->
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
                
                <!-- Company Search Overlay -->
                <div class="search-dropdown shadow" v-if="searchCompanyResult.length > 0">
                    <ul class="list-unstyled mb-0">
                        <li v-for="result in searchCompanyResult" :key="result.user_id">
                            <router-link 
                              :to="`/admin/CompanyProfile/${result.user_id}`"
                              class="search-item d-block p-2 text-decoration-none"
                              @click="clearCompanySearch"
                            >
                                <div class="d-flex align-items-center">
                                    <div class="text-dark fw-bold">{{ result.username }}</div>
                                    <div v-if="result.status === 'approved'" class="ms-2">✅</div>
                                </div>
                                <div class="text-muted small">{{ result.company_name }}</div>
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
            <div v-if="route.name !== 'admin-dashboard'">
              <button @click="goBack" class="btn btn-light">
                ↩️ Back
              </button>
            </div>
            <RouterView />
        </div>
      </div>
    </main>
  </div>
</template>

<style scoped>
.admin-wrapper {
  min-height: 100vh;
  background-color: #f8f9fa;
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
  background-color: #f8f9fa;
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