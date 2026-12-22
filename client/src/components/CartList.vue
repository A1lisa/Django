<script setup>
import { onBeforeMount, ref, computed } from 'vue';
import axios from 'axios';

const cart = ref({ id: null, items: [], total: '0' });
const deliveryDate = ref('');
const deliveryAddress = ref('');
const deliveryPhone = ref('');
const subscription = ref(false);
const subPeriod = ref(3);
const message = ref('');

const isEmpty = computed(() => cart.value.items.length === 0);
const canSubscribe = computed(() => cart.value.can_subscribe);

async function loadCart() {
  const r = await axios.get('/api/Order/cart/');
  cart.value = r.data;
}

function showError(e) {
  message.value = e.response?.data?.detail || 'Что-то пошло не так, попробуйте ещё раз';
}

async function setQuantity(item, quantity) {
  try {
    const r = await axios.post('/api/Order/cart-set/', { item: item.id, quantity });
    cart.value = r.data;
    message.value = '';
  } catch (e) {
    showError(e);
  }
}

async function removeItem(item) {
  try {
    const r = await axios.post('/api/Order/cart-remove/', { item: item.id });
    cart.value = r.data;
  } catch (e) {
    showError(e);
  }
}

async function checkout() {
  if (!deliveryDate.value) {
    message.value = 'Укажите дату доставки';
    return;
  }
  try {
    const r = await axios.post('/api/Order/cart-checkout/', {
      delivery_date: deliveryDate.value,
      delivery_address: deliveryAddress.value,
      delivery_phone: deliveryPhone.value,
      subscription: subscription.value,
      sub_period: subPeriod.value,
    });
    message.value = `Заказ №${r.data.id} оформлен`;
    await loadCart();
  } catch (e) {
    showError(e);
  }
}

onBeforeMount(loadCart);
</script>

<template>
  <h2 class="mb-3">Корзина</h2>

  <div v-if="message" class="alert alert-info">{{ message }}</div>

  <div v-if="isEmpty" class="text-muted">В корзине пока ничего нет</div>

  <div
    v-for="item in cart.items"
    :key="item.id"
    class="d-flex justify-content-between align-items-center border p-2 mb-2"
  >
    <div>{{ item.product_name }} — {{ item.price }} ₽</div>
    <div class="d-flex align-items-center gap-2">
      <button class="btn btn-outline-secondary btn-sm" @click="setQuantity(item, item.quantity - 1)">−</button>
      <span>{{ item.quantity }}</span>
      <button class="btn btn-outline-secondary btn-sm" @click="setQuantity(item, item.quantity + 1)">+</button>
    </div>
    <div>{{ item.line_total }} ₽</div>
    <button class="btn btn-danger btn-sm" @click="removeItem(item)">
      <i class="bi bi-x"></i>
    </button>
  </div>

  <div v-if="!isEmpty">
    <div class="fw-bold mb-3">Итого: {{ cart.total }} ₽</div>

    <form @submit.prevent="checkout" class="row g-2">
      <div class="col-md-4">
        <label class="form-label">Дата доставки</label>
        <input type="datetime-local" class="form-control" v-model="deliveryDate" required />
      </div>
      <div class="col-md-4">
        <label class="form-label">Адрес доставки</label>
        <input type="text" class="form-control" v-model="deliveryAddress" placeholder="Если пусто — адрес из профиля" />
      </div>
      <div class="col-md-2">
        <label class="form-label">Телефон</label>
        <input type="text" class="form-control" v-model="deliveryPhone" placeholder="Если пусто — из профиля" />
      </div>
      <div v-if="canSubscribe" class="col-md-6 d-flex align-items-center gap-2">
        <input id="sub" type="checkbox" class="form-check-input mt-0" v-model="subscription" />
        <label for="sub" class="mb-0">Оформить как подписку, на</label>
        <select class="form-select w-auto" v-model.number="subPeriod" :disabled="!subscription">
          <option :value="1">1 месяц</option>
          <option :value="3">3 месяца</option>
          <option :value="6">6 месяцев</option>
          <option :value="12">12 месяцев</option>
        </select>
      </div>
      <div class="col-md-2 d-flex align-items-end">
        <button class="btn btn-primary w-100">Оформить</button>
      </div>
    </form>
  </div>
</template>