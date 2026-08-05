import { defineStore } from 'pinia'
import axios from 'axios'
import api from '../api'

axios.defaults.withCredentials = true;


export const useAuthStore = defineStore('auth', {
  state: () => ({
    user: null,
    isLoggedIn: false,
    isAuthLoaded: false,
  }),
  actions: {
    async checkAuth() {
        try {
            const response = await api.get('/auth/me');
            this.user = { id: response.data.user_id, role: response.data.role };
            this.isLoggedIn = true;
        } catch (error) {
            this.user = null;
            this.isLoggedIn = false;
        } finally {
            this.isAuthLoaded = true;
      }
    },

    async login(credentials) {
      const response = await api.post('/auth/login', credentials);
      this.user = { role: response.data.role };
      this.isLoggedIn = true;
      return response;
    },
    
    async logout() {
      try {
        await api.post('/auth/logout')
        this.user = null
        this.isLoggedIn = false
        this.isAuthLoaded = true
      } catch (error) {
        console.error('Logout failed:', error)
      }
    },
  },
})