import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

// Import Views
import Login from '@/components/views/Login.vue'
import Register from '@/components/views/Register.vue'
import AdminDashboard from '@/components/views/admin/AdminDashboard.vue'
import CompanyDashboard from '@/components/views/company/CompanyDashboard.vue'
import StudentDashboard from '@/components/views/student/StudentDashboard.vue'
import StudentProfile from '@/components/views/admin/StudentProfile.vue'
import CompanyProfile from '@/components/views/admin/CompanyProfile.vue'
import DriveDetails from '@/components/views/admin/DriveDetails.vue'
import ApplicationDetails from '@/components/views/admin/ApplicationDetails.vue'


const routes = [
    {
      path: '/',
      redirect: '/login'
    },
    {
      path: '/login',
      name: 'login',
      component: Login
    },
    {
      path: '/register',
      name: 'register',
      component: Register
    },
    // Role-based Dashboards
    {
      path: '/admin/dashboard',
      name: 'admin-dashboard',
      component: AdminDashboard,
      meta: { requiresAuth: true, role: 'admin' }
    },
    {
      path: '/company/dashboard',
      name: 'company-dashboard',
      component: CompanyDashboard,
      meta: { requiresAuth: true, role: 'company' }
    },
    {
      path: '/student/dashboard',
      name: 'student-dashboard',
      component: StudentDashboard,
      meta: { requiresAuth: true, role: 'student' }
    },
    {
      path: '/admin/StudentProfile/:user_id',
      name: 'student-profile',
      component: StudentProfile,
      meta: { requiresAuth: true, role: 'admin' }
    },
    {
      path: '/admin/CompanyProfile/:user_id',
      name: 'company-profile',
      component: CompanyProfile,
      meta: { requiresAuth: true, role: 'admin' }
    },
    {
      path: '/admin/DriveProfile/:drive_id',
      name: 'drive-profile',
      component: DriveDetails,
      meta: { requiresAuth: true, role: 'admin' }
    },
    {
      path: '/admin/ApplicationProfile/:application_id',
      name: 'application-profile',
      component: ApplicationDetails,
      meta: { requiresAuth: true, role: 'admin' }
    }
]
const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes
})

// Basic Navigation Guard to protect dashboard routes
router.beforeEach(async (to, from, next) => {

  const authStore = useAuthStore()
  
  if(!authStore.isAuthLoaded) {
    await authStore.checkAuth()
  }
  
  const isAuthenticated = authStore.isLoggedIn
  const userRole = authStore.user ? authStore.user.role : null
  if (to.meta.requiresAuth && !isAuthenticated) {
    next('/login')
  } else if (to.meta.requiresAuth && to.meta.role !== userRole) {
    next('/login') 
  } else {
    next()
  }
})

export default router