<script setup>
import { onBeforeMount, ref } from 'vue';
import axios from 'axios';

const orders = ref([]);
const customers = ref([]);
const customersById = ref({});
const orderToAdd = ref({});
const orderToEdit = ref({});

onBeforeMount(() => {
  fetchOrders();
  fetchCustomers();
});

async function fetchOrders() {
  const r = await axios.get("/api/Order/");
  orders.value = r.data;
}

async function fetchCustomers() {
  const r = await axios.get("/api/Customer/");
  customers.value = r.data;
  customersById.value = Object.fromEntries(r.data.map(c => [c.id, c]));
}

async function onOrderAdd() {
  const now = new Date().toISOString();
  await axios.post("/api/Order/", {
    ...orderToAdd.value,
    date_order: now,
    delivery_date: now,
    total_amount: 0,
    subscription: false,
    sub_period: 0,
    start_data: now.slice(0, 10),
    end_data: now.slice(0, 10),
    auto_renew: false,
  });
  await fetchOrders(); // переподтягиваю
}

async function onRemoveClick(order) {
  await axios.delete(`/api/Order/${order.id}/`);
  await fetchOrders(); // переподтягиваю
}

async function onOrderEditClick(order) {
  orderToEdit.value = { ...order };
}

async function onUpdateOrder() {
  await axios.put(`/api/Order/${orderToEdit.value.id}/`, {
    ...orderToEdit.value,
  });
  await fetchOrders();
}
</script>

<template>
  <h2>Заказы</h2>

  <form @submit.prevent.stop="onOrderAdd" class="row g-2 mb-4">
    <div class="col">
      <div class="form-floating">
        <select class="form-select" v-model="orderToAdd.customer" required>
          <option :value="c.id" v-for="c in customers" :key="c.id">{{ c.full_name }}</option>
        </select>
        <label for="floatingInput">Клиент</label>
      </div>
    </div>
    <div class="col">
      <div class="form-floating">
        <input type="text" class="form-control" v-model="orderToAdd.status" required />
        <label for="floatingInput">Статус</label>
      </div>
    </div>
    <div class="col-auto">
      <button class="btn btn-primary">
        Добавить
      </button>
    </div>
  </form>

  <div v-for="item in orders" class="student-item d-flex justify-content-between align-items-center border p-2 mb-2">
    <div>Заказ №{{ item.id }} — {{ item.status }}</div>
    <div>{{ customersById[item.customer]?.full_name || 'Без клиента' }}</div>
    <div>
      <button
        class="btn btn-success me-2"
        @click="onOrderEditClick(item)"
        data-bs-toggle="modal"
        data-bs-target="#editOrderModal"
      >
        <i class="bi bi-pen-fill"></i>
      </button>
      <button class="btn btn-danger" @click="onRemoveClick(item)">
        <i class="bi bi-x"></i>
      </button>
    </div>
  </div>

  <div class="modal fade" id="editOrderModal" tabindex="-1">
    <div class="modal-dialog">
      <div class="modal-content">
        <div class="modal-header">
          <h1 class="modal-title fs-5">редактировать</h1>
          <button type="button" class="btn-close" data-bs-dismiss="modal" aria-label="Close"></button>
        </div>
        <div class="modal-body">
          <div class="form-floating mb-2">
            <select class="form-select" v-model="orderToEdit.customer">
              <option :value="c.id" v-for="c in customers" :key="c.id">{{ c.full_name }}</option>
            </select>
            <label for="floatingInput">Клиент</label>
          </div>
          <div class="form-floating">
            <input type="text" class="form-control" v-model="orderToEdit.status" />
            <label for="floatingInput">Статус</label>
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
            @click="onUpdateOrder"
          >
            Сохранить
          </button>
        </div>
      </div>
    </div>
  </div>
</template>