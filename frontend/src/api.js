import axios from 'axios';

const currentHost = window.location.hostname;

const api = axios.create({
  baseURL: `http://${currentHost}:5000/api`,
  withCredentials: true,
  timeout: 2000,
});

api.interceptors.request.use((config) => {
  const match = document.cookie.match(new RegExp('(^|;\\s*)(csrf_access_token)=([^;]*)'));
  
  if (match) {
    config.headers['X-CSRF-TOKEN'] = match[3];
  }
  
  return config;
}, (error) => {
  return Promise.reject(error);
});

export default api;