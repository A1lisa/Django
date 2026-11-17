<script setup>
import { onBeforeMount } from 'vue';
import axios from 'axios';
import Cookies from 'js-cookie';

onBeforeMount(() => {
  axios.defaults.headers.common['X-CSRFToken'] = Cookies.get("csrftoken");
});
</script>

<template>
  <div class="container mt-4">
    <nav class="navbar navbar-expand-lg bg-body-tertiary mb-4">
      <div class="container-fluid">
        <div class="collapse navbar-collapse justify-content-between" id="navbarNavDropdown">
          
          <ul class="navbar-nav">
            <li class="nav-item">
              <router-link class="nav-link" to="/categories">Категории</router-link>
            </li>
            <li class="nav-item">
              <router-link class="nav-link" to="/products">Товары</router-link>
            </li>
            <li class="nav-item">
              <router-link class="nav-link" to="/customers">Клиенты</router-link>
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
          </ul>

          <ul class="navbar-nav">
            <li class="nav-item dropdown">
              <a class="nav-link dropdown-toggle" href="#" role="button" data-bs-toggle="dropdown" aria-expanded="false">
                Пользователь
              </a>
              <ul class="dropdown-menu">
                <li>
                  <a class="dropdown-item" href="/admin/">Админка</a>
                </li>
              </ul>
            </li>
          </ul>

        </div>
      </div>
    </nav>

    <router-view></router-view>
  </div>
</template>