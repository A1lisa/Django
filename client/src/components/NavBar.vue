<script setup>
import { onBeforeMount, ref } from 'vue';
import axios from 'axios';

const me = ref({ is_authenticated: false });

onBeforeMount(async () => {
  const r = await axios.get('/api/profile/me/');
  me.value = r.data;
});

async function onLogoutButtonClick() {
  await axios.post('/api/profile/logout/');
  me.value = { is_authenticated: false };
  window.location.reload();
}
</script>

<template>
  <nav class="navbar navbar-expand-sm bg-body-tertiary">
    <div class="container-fluid">
      <a class="navbar-brand" href="/">Цветочный магазин</a>
      <button class="navbar-toggler" type="button" data-bs-toggle="collapse" data-bs-target="#navbarNav"
        aria-controls="navbarNav" aria-expanded="false" aria-label="Toggle navigation">
        <span class="navbar-toggler-icon"></span>
      </button>
      <div class="collapse navbar-collapse w-100 justify-content-between" id="navbarNav">
        <ul class="navbar-nav">
          <li class="nav-item">
            <router-link class="nav-link" to="/categories">Категории</router-link>
          </li>
          <li class="nav-item">
            <router-link class="nav-link" to="/products">Товары</router-link>
          </li>
          <li class="nav-item">
            <router-link class="nav-link" to="/orders">Заказы</router-link>
          </li>
          <li class="nav-item">
            <router-link class="nav-link" to="/order-items">Состав заказов</router-link>
          </li>
          <li class="nav-item">
            <router-link class="nav-link" to="/subscriptions">Логи подписок</router-link>
          </li>
          <li class="nav-item">
            <a class="nav-link" href="/admin/">Админка</a>
          </li>
        </ul>
        <div role="search" class="d-flex align-items-center gap-2">
          Авторизован: {{ me.is_authenticated ? me.username : 'гость' }}
          <button v-if="me.is_authenticated" class="btn btn-outline-success" @click="onLogoutButtonClick">
            Выйти
          </button>
        </div>
      </div>
    </div>
  </nav>
</template>