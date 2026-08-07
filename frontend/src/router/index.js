import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

// Import Views
import Login from '@/components/views/Login.vue'
import Register from '@/components/views/Register.vue'
import AdminDashboard from '@/components/views/admin/AdminDashboard.vue'
import CompanyDashboard from '@/components/views/company/CompanyDashboard.vue'
import StudentDashboard from '@/components/views/student/StudentDashboard.vue'
import OrganisationDetails from '@/components/views/student/OrganisationDetails.vue'
import StudentDriveDetails from '@/components/views/student/DriveDetails.vue'
import AdminStudentProfile from '@/components/views/admin/StudentProfile.vue'
import AdminCompanyProfile from '@/components/views/admin/CompanyProfile.vue'
import DriveDetailsAdmin from '@/components/views/admin/DriveDetails.vue'
import ApplicationDetailsAdmin from '@/components/views/admin/ApplicationDetails.vue'
import DriveForm from '@/components/views/company/DriveForm.vue'
import DriveProfileCompany from '@/components/views/company/DriveDetails.vue'
import ApplicationDetailsCompany from '@/components/views/company/ApplicationDetails.vue'
import ApplicationHistory from '@/components/views/student/ApplicationHistory.vue'
import AdminBase from '@/components/views/admin/AdminBase.vue'
import Report from '@/components/views/admin/Report.vue'
import StudentBase from '@/components/views/student/StudentBase.vue'
import StudentProfile from '@/components/views/student/StudentProfile.vue'
import CompanyBase from '@/components/views/company/CompanyBase.vue'
import CompanyProfile from '@/components/views/company/CompanyProfile.vue'


const getDashboardRoute = (role) => {
  if (role === 'admin') return '/admin'
  if (role === 'company') return '/company/dashboard'
  if (role === 'student') return '/student/dashboard'
  return '/login'
}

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
      path: '/admin',
      component: AdminBase,
      meta: { requiresAuth: true, role: 'admin' },
      redirect: '/admin/dashboard',
      children: [
        {
          path: 'report',
          name: 'admin-report',
          component: Report,
          meta: { requiresAuth: true, role: 'admin' }
        },
        {
          path: 'dashboard',
          name: 'admin-dashboard',
          component: AdminDashboard,
          meta: { requiresAuth: true, role: 'admin' }
        },
        {
          path: 'StudentProfile/:user_id',
          name: 'admin-student-profile',
          component: AdminStudentProfile,
          meta: { requiresAuth: true, role: 'admin' }
        },
        {
          path: 'CompanyProfile/:user_id',
          name: 'admin-company-profile',
          component: AdminCompanyProfile,
          meta: { requiresAuth: true, role: 'admin' }
        },
        {
          path: 'DriveProfile/:drive_id',
          name: 'drive-profile',
          component: DriveDetailsAdmin,
          meta: { requiresAuth: true, role: 'admin' }
        },
        {
          path: '/admin/ApplicationProfile/:application_id',
          name: 'application-profile',
          component: ApplicationDetailsAdmin,
          meta: { requiresAuth: true, role: 'admin' }
        }
      ] 

    },

    {
      path: '/student',
      component: StudentBase,
      meta: { requiresAuth: true, role: 'student' },
      redirect: '/student/dashboard',
      children: [
          {
            path: 'dashboard',
            name: 'student-dashboard',
            component: StudentDashboard,
            meta: { requiresAuth: true, role: 'student' }
          },
          {
            path: 'organisation/:company_id',
            name: 'student-organisation-details',
            component: OrganisationDetails,
            meta: { requiresAuth: true, role: 'student' }
          },
          {
            path: 'drive/:drive_id',
            name: 'student-drive-details',
            component: StudentDriveDetails,
            meta: { requiresAuth: true, role: 'student' }
          },
          {
            path: 'application-history',
            name: 'application-history',
            component: ApplicationHistory,
            meta: { requiresAuth: true, role: 'student' }
          },
          {
            path: 'Profile',
            name: 'student-profile',
            component: StudentProfile,
            meta: { requiresAuth: true, role: 'student' }
          }

      ]
    },
    {
      path: '/company',
      name: 'company',
      component: CompanyBase, 
      meta: { requiresAuth: true, role: 'company' },  
      redirect: '/company/dashboard',
      children: [
        {
          path: 'dashboard',
          name: 'company-dashboard',
          component: CompanyDashboard,
          meta: { requiresAuth: true, role: 'company' }
        },
        
        {
          path: 'Profile',
          name: 'company-profile',
          component: CompanyProfile,
          meta: { requiresAuth: true, role: 'company' }
        },
        {
          path: 'createDrive',
          name: 'drive-form',
          component: DriveForm,
          meta: { requiresAuth: true, role: 'company' }
        },
        {
          path: 'drive/:drive_id',
          name: 'drive-profile-company',
          component: DriveProfileCompany,
          meta: { requiresAuth: true, role: 'company' }
        },
        {
          path: 'drive/:drive_id/application',
          name: 'application-profile-company',
          component: ApplicationDetailsCompany,
          meta: { requiresAuth: true, role: 'company' }
        },
      ]
    }

    
    
]
const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes
})

// Basic Navigation Guard to protect dashboard routes
router.beforeEach(async (to, from, next) => {
  const authStore = useAuthStore()
  const publicRoutes = ['login', 'register']

  if (!authStore.isAuthLoaded && !publicRoutes.includes(to.name)) {
    await authStore.checkAuth()
  }

  const isAuthenticated = authStore.isLoggedIn
  const userRole = authStore.user ? authStore.user.role : null

  if ((to.name === 'login' || to.name === 'register') && isAuthenticated && userRole) {
    next(getDashboardRoute(userRole))
    return
  }

  if (to.meta.requiresAuth && !isAuthenticated) {
    next('/login')
  } else if (to.meta.requiresAuth && to.meta.role && to.meta.role !== userRole) {
    next('/login')
  } else {
    next()
  }
})

export default router