<script setup>
import { ref } from "vue";
import { useRouter } from "vue-router";
import axios from "axios";
import useProfileStore from "@/stores/profileStore";

const router = useRouter();
const profileStore = useProfileStore();

const form = ref({ username: "", password: "", full_name: "", email: "", phone: "", address: "" });
const error = ref("");

async function onRegister() {
  error.value = "";
  try {
    await axios.post("/api/profile/register/", { ...form.value });
    await profileStore.fetchMe();
    router.push("/");
  } catch (e) {
    error.value = e.response?.data?.error || "Не удалось зарегистрироваться";
  }
}
</script>

<template>
  <div class="d-flex justify-content-center p-4">
    <form style="width: 400px" @submit.prevent.stop="onRegister">
      <h3 class="mb-3">Регистрация</h3>

      <div v-if="error" class="alert alert-danger">{{ error }}</div>

      <div class="form-floating mb-2">
        <input type="text" class="form-control" v-model="form.username" required />
        <label>Логин</label>
      </div>
      <div class="form-floating mb-2">
        <input type="password" class="form-control" v-model="form.password" required />
        <label>Пароль</label>
      </div>
      <div class="form-floating mb-2">
        <input type="text" class="form-control" v-model="form.full_name" required />
        <label>Имя</label>
      </div>
      <div class="form-floating mb-2">
        <input type="email" class="form-control" v-model="form.email" required />
        <label>Email</label>
      </div>
      <div class="form-floating mb-2">
        <input type="text" class="form-control" v-model="form.phone" required />
        <label>Телефон</label>
      </div>
      <div class="form-floating mb-3">
        <input type="text" class="form-control" v-model="form.address" />
        <label>Адрес доставки</label>
      </div>

      <button class="btn btn-primary w-100">Зарегистрироваться</button>
    </form>
  </div>
</template>