<script setup>
import { onBeforeMount, ref } from 'vue';
import axios from 'axios';

const orderItems = ref([]);
const orders = ref([]);
const ordersById = ref({});
const products = ref([]);
const productsById = ref({});
const orderItemToAdd = ref({});
const orderItemToEdit = ref({});

onBeforeMount(() => {
  fetchOrderItems();
  fetchOrders();
  fetchProducts();
});

async function fetchOrderItems() {
  const r = await axios.get("/api/OrderItem/");
  orderItems.value = r.data;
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
  await fetchOrderItems(); // переподтягиваю
}

async function onRemoveClick(orderItem) {
  await axios.delete(`/api/OrderItem/${orderItem.id}/`);
  await fetchOrderItems(); // переподтягиваю
}

async function onOrderItemEditClick(orderItem) {
  orderItemToEdit.value = { ...orderItem };
}

async function onUpdateOrderItem() {
  await axios.put(`/api/OrderItem/${orderItemToEdit.value.id}/`, {
    ...orderItemToEdit.value,
  });
  await fetchOrderItems();
}
</script>

<template>
  <h2>Состав заказов</h2>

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

  <div v-for="item in orderItems" class="student-item d-flex justify-content-between align-items-center border p-2 mb-2">
    <div>{{ productsById[item.product]?.name || 'Товар удален' }} (Кол-во: {{ item.quantity }})</div>
    <div>Заказ №{{ item.order }}</div>
    <div>
      <button
        class="btn btn-success me-2"
        @click="onOrderItemEditClick(item)"
        data-bs-toggle="modal"
        data-bs-target="#editOrderItemModal"
      >
        <i class="bi bi-pen-fill"></i>
      </button>
      <button class="btn btn-danger" @click="onRemoveClick(item)">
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