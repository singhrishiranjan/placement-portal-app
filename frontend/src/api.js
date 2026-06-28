import axios from 'axios';


const currentHost = window.location.hostname;
const api = axios.create({
  baseURL: `http://${currentHost}:5000/api`,
  withCredentials: true,
});

export default api;