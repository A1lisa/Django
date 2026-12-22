<script setup>
import { onBeforeMount, ref, computed } from 'vue';
import axios from 'axios';

import { storeToRefs } from 'pinia';
import useProfileStore from '@/stores/profileStore';

const profileStore = useProfileStore();
const { canManage } = storeToRefs(profileStore);

const orderItems = ref([]);
const orders = ref([]);
const ordersById = ref({});
const products = ref([]);
const productsById = ref({});
const orderItemToAdd = ref({});
const orderItemToEdit = ref({});
const stats = ref({});

const orderStatusLabels = {
  'Новый': 'Новый',
  'Подтверждён': 'Подтверждён',
  'В доставке': 'В доставке',
  'Доставлен': 'Доставлен',
  'Отменён': 'Отменён',
};
const filters = ref({
  order: '',
  product: '',
  quantity: '',
  price: '',
});

const filteredOrderItems = computed(() => orderItems.value.filter(i => {
  const f = filters.value;

  if (f.order && String(i.order) !== String(f.order)) return false;
  if (f.product && String(i.product) !== String(f.product)) return false;
  if (f.quantity !== '' && Number(i.quantity) < Number(f.quantity)) return false;
  if (f.price !== '' && Number(i.price) < Number(f.price)) return false;

  return true;
}));

async function fetchStats() {
  const r = await axios.get('/api/OrderItem/stats/');
  stats.value = r.data;
}

onBeforeMount(() => {
  fetchOrderItems();
  fetchOrders();
  fetchProducts();
});

async function fetchOrderItems() {
  const r = await axios.get("/api/OrderItem/");
  orderItems.value = r.data;
  await fetchStats();
}

async function fetchOrders() {
  const r = await axios.get("/api/Order/");
  orders.value = r.data;
  ordersById.value = Object.fromEntries(r.data.map(o => [o.id, o]));
}

async function fetchProducts() {
  const r = await axios.get("/api/Product/");
  products.value = r.data;
  productsById.value = Object.fromEntries(r.data.map(p => [p.id, p]));
}

async function onOrderItemAdd() {
  await axios.post("/api/OrderItem/", {
    ...orderItemToAdd.value,
  });
  await fetchOrderItems(); 
}

async function onRemoveClick(orderItem) {
  await axios.delete(`/api/OrderItem/${orderItem.id}/`);
  await fetchOrderItems(); 
}

async function onOrderItemEditClick(orderItem) {
  orderItemToEdit.value = { ...orderItem };
}

async function onUpdateOrderItem() {
  await axios.put(`/api/OrderItem/${orderItemToEdit.value.id}/`, {
    ...orderItemToEdit.value,
    ...orderItemToEdit.value.quantity && { quantity: orderItemToEdit.value.quantity },
    ...orderItemToEdit.value.price && { price: orderItemToEdit.value.price },
  });
  await fetchOrderItems();
}
</script>

<template>
  <h2>Состав заказов</h2>
  <div class="row g-2 mb-3">
    <div class="col"><strong>Всего позиций:</strong> {{ stats.count || 0 }}</div>
    <div class="col"><strong>Общее кол-во:</strong> {{ stats.total_quantity || 0 }}</div>
    <div class="col"><strong>Выручка:</strong> {{ Number(stats.revenue || 0).toFixed(2) }} ₽</div>
    <div class="col"><strong>Средняя цена:</strong> {{ Number(stats.avg_price || 0).toFixed(2) }} ₽</div>
    <div class="col"><strong>Товаров:</strong> {{ stats.products || 0 }}</div>
    <div class="col"><strong>Заказов:</strong> {{ stats.orders || 0 }}</div>
  </div>

    <div class="row g-2 mb-3">
    <div class="col">
      <select class="form-select form-select-sm" v-model="filters.order">
        <option value="">Все заказы</option>
        <option :value="o.id" v-for="o in orders" :key="o.id">Заказ №{{ o.id }}</option>
      </select>
    </div>
    <div class="col">
      <select class="form-select form-select-sm" v-model="filters.product">
        <option value="">Все товары</option>
        <option :value="p.id" v-for="p in products" :key="p.id">{{ p.name }}</option>
      </select>
    </div>
    <div class="col-auto">
      <input type="number" class="form-control form-control-sm" v-model="filters.quantity" placeholder="Кол-во от" />
    </div>
    <div class="col-auto">
      <input type="number" step="0.01" class="form-control form-control-sm" v-model="filters.price" placeholder="Цена от" />
    </div>
  </div>

  <form @submit.prevent.stop="onOrderItemAdd" class="row g-2 mb-4">
    <div class="col">
      <div class="form-floating">
        <select class="form-select" v-model="orderItemToAdd.order" required>
          <option :value="o.id" v-for="o in orders" :key="o.id">Заказ №{{ o.id }}</option>
        </select>
        <label for="floatingInput">Заказ</label>
      </div>
    </div>
    <div class="col">
      <div class="form-floating">
        <select class="form-select" v-model="orderItemToAdd.product" required>
          <option :value="p.id" v-for="p in products" :key="p.id">{{ p.name }}</option>
        </select>
        <label for="floatingInput">Товар</label>
      </div>
    </div>
    <div class="col">
      <div class="form-floating">
        <input type="number" class="form-control" v-model="orderItemToAdd.quantity" required />
        <label for="floatingInput">Количество</label>
      </div>
    </div>
    <div class="col">
      <div class="form-floating">
        <input type="number" step="0.01" class="form-control" v-model="orderItemToAdd.price" required />
        <label for="floatingInput">Цена</label>
      </div>
    </div>
    <div class="col-auto">
      <button class="btn btn-primary">
        Добавить
      </button>
    </div>
  </form>

  <div
    v-for="item in filteredOrderItems"
    :key="item.id"
    class="d-flex justify-content-between align-items-start border rounded p-3 mb-2"
  >
    <div>
      <div class="fw-bold">{{ productsById[item.product]?.name || 'Товар удалён' }}</div>
      <div class="small text-muted">        
        Заказ №{{ item.order }} · {{ orderStatusLabels[ordersById[item.order]?.status] || ordersById[item.order]?.status || '—' }}
      </div>
      <div>Количество: {{ item.quantity }} · цена: {{ item.price }} ₽</div>
      <div>Сумма: {{ (Number(item.price) * item.quantity).toFixed(2) }} ₽</div>
    </div>
    <div v-if="canManage" class="d-flex gap-2">
      <button class="btn btn-success btn-sm" @click="onOrderItemEditClick(item)" data-bs-toggle="modal" data-bs-target="#editOrderItemModal">
        <i class="bi bi-pen-fill"></i>
      </button>
      <button class="btn btn-danger btn-sm" @click="onRemoveClick(item)">
        <i class="bi bi-x"></i>
      </button>
    </div>
  </div>

  <div class="modal fade" id="editOrderItemModal" tabindex="-1">
    <div class="modal-dialog">
      <div class="modal-content">
        <div class="modal-header">
          <h1 class="modal-title fs-5">редактировать</h1>
          <button type="button" class="btn-close" data-bs-dismiss="modal" aria-label="Close"></button>
        </div>
        <div class="modal-body">
          <div class="form-floating mb-2">
            <select class="form-select" v-model="orderItemToEdit.order">
              <option :value="o.id" v-for="o in orders" :key="o.id">Заказ №{{ o.id }}</option>
            </select>
            <label for="floatingInput">Заказ</label>
          </div>
          <div class="form-floating mb-2">
            <select class="form-select" v-model="orderItemToEdit.product">
              <option :value="p.id" v-for="p in products" :key="p.id">{{ p.name }}</option>
            </select>
            <label for="floatingInput">Товар</label>
          </div>
          <div class="form-floating mb-2">
            <input type="number" class="form-control" v-model="orderItemToEdit.quantity" />
            <label for="floatingInput">Количество</label>
          </div>
          <div class="form-floating">
            <input type="number" step="0.01" class="form-control" v-model="orderItemToEdit.price" />
            <label for="floatingInput">Цена</label>
          </div>
        </div>
        <div class="modal-footer">
          <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">
            Close
          </button>
          <button
            data-bs-dismiss="modal"
            type="button"
            class="btn btn-primary"
            @click="onUpdateOrderItem"
          >
            Сохранить
          </button>
        </div>
      </div>
    </div>
  </div>
</template>