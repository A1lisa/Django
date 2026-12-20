import { defineStore } from "pinia";
import { ref, onBeforeMount, computed } from "vue";
import axios from "axios";
import Cookies from "js-cookie";
import { useRouter } from "vue-router";

const useProfileStore = defineStore('profileStore', () => {

    const isAuthenticated = ref(false);
    const username = ref(null);
    const role = ref(null);
    const userId = ref(null);
    const isSuperuser=ref(false);
    const router = useRouter();
    //const isManager=computed(() => isAuthenticated.value && role.value!==2);

    async function fetchMe() {
        const r = await axios.get("/api/profile/me/");
        axios.defaults.headers.common['X-CSRFToken'] = Cookies.get("csrftoken");
        isAuthenticated.value = r.data.is_authenticated;
        username.value = r.data.is_authenticated ? r.data.username : null;
        role.value = r.data.is_authenticated ? r.data.role : null;
        userId.value = r.data.is_authenticated ? r.data.id : null;
        isSuperuser.value = r.data.is_authenticated ? r.data.is_superuser : false;
    }

    const canManage = computed(() => isAuthenticated.value && (role.value === 1 || isSuperuser.value));
    const isCustomer = computed(() => isAuthenticated.value && !canManage.value);

    async function login(username, password) {
        const r = await axios.post('/api/profile/login/', {
            username: username,
            password: password
        })
        await fetchMe();
        router.push("/");
    }

    async function logout() {
        await axios.post("/api/profile/logout/")
        await fetchMe();
        router.push("/");
    }

    onBeforeMount(() => {
        fetchMe();
    });

    return {
        isAuthenticated,
        username,
        role,
        userId,
        isSuperuser,
        canManage,
        isCustomer,
        //isManager,

        fetchMe,
        login,
        logout
    }

})

export default useProfileStore;
