<script setup>
import { useRouter, useRoute } from 'vue-router';
import { useAuthStore } from '@/stores/auth';

const router = useRouter();
const route = useRoute();
const authStore = useAuthStore();

const logout = async () => {
    try {
        await authStore.logout();
        router.replace('/login');
    } catch (error) {
        console.error('Logout failed:', error);
    }
};

const createDrive = () => {
    router.push('/company/createDrive');
};

const goBack = () => {
    router.back();
};
</script>

<template>
  <div class="company-wrapper">
    <!-- Green Navbar -->
    <nav class="navbar navbar-expand-lg navbar-dark bg-success py-3">
      <div class="container-fluid d-flex flex-wrap">
        
        <!-- Left Side: Heading -->
        <router-link
            to="/company/dashboard"
            class="navbar-brand mb-2 mb-lg-0 btn btn-success fw-bold text-white px-3 py-2 rounded"
        >
            Company Dashboard
        </router-link>

        <!-- Right Side: Items -->
        <div class="ms-auto w-100 d-lg-flex w-lg-auto">
          <div class="d-flex flex-column flex-lg-row align-items-lg-center gap-3 w-100">
            
            <!-- Create Drive Button -->
            <button class="btn btn-outline-light btn-sm" @click="createDrive">
                Create Drive
            </button>

            <!-- Profile Button -->
            <router-link to="/company/Profile" class="text-decoration-none">
              <button class="btn btn-outline-light btn-sm w-100 d-flex align-items-center justify-content-center gap-2">
                Profile
              </button>
            </router-link>

            <!-- Logout Button -->
            <button @click="logout" class="btn btn-danger btn-sm w-100 w-lg-auto mt-2 mt-lg-0 d-flex align-items-center justify-content-center gap-2">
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
            <div v-if="route.name !== 'company-dashboard'">
              <button @click="goBack" class="btn btn-light shadow-sm">
                ↩️ Back
              </button>
            </div>
            
            <!-- Content Injected Here -->
            <RouterView />
            
        </div>
      </div>
    </main>
  </div>
</template>

<style scoped>
.company-wrapper {
  min-height: 100vh;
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