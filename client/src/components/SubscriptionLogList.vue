<script setup>
import { onBeforeMount, ref, computed } from 'vue';
import axios from 'axios';

const subscriptionLogs = ref([]);
const orders = ref([]);
const ordersById = ref({});
const subscriptionLogToAdd = ref({});
const subscriptionLogToEdit = ref({});
const stats = ref({});

const filters = ref({
  id: '',
  status: '',
  order: '',
  dateFrom: '',
  dateTo: '',
});

const filteredSubscriptionLogs = computed(() => subscriptionLogs.value.filter(l => {
  const f = filters.value;

  if (f.id && !String(l.id).includes(f.id)) return false;
  if (f.status && !(l.status || '').toLowerCase().includes(f.status.toLowerCase())) return false;
  if (f.order && String(l.order) !== String(f.order)) return false;
  if (f.dateFrom && l.date_order < f.dateFrom) return false;
  if (f.dateTo && l.date_order > f.dateTo) return false;

  return true;
}));

async function fetchStats() {
  const r = await axios.get('/api/Subscription/stats/');
  stats.value = r.data;
}

onBeforeMount(() => {
  fetchSubscriptionLogs();
  fetchOrders();
});

async function fetchSubscriptionLogs() {
  const r = await axios.get("/api/Subscription/");
  subscriptionLogs.value = r.data;
  await fetchStats();
}

async function fetchOrders() {
  const r = await axios.get("/api/Order/");
  orders.value = r.data;
  ordersById.value = Object.fromEntries(r.data.map(o => [o.id, o]));
}

async function onSubscriptionLogAdd() {
  await axios.post("/api/Subscription/", {
    ...subscriptionLogToAdd.value,
  });
  await fetchSubscriptionLogs(); // переподтягиваю
}

async function onRemoveClick(subscriptionLog) {
  await axios.delete(`/api/Subscription/${subscriptionLog.id}/`);
  await fetchSubscriptionLogs(); // переподтягиваю
}

async function onSubscriptionLogEditClick(subscriptionLog) {
  subscriptionLogToEdit.value = { ...subscriptionLog };
}

async function onUpdateSubscriptionLog() {
  await axios.put(`/api/Subscription/${subscriptionLogToEdit.value.id}/`, {
    ...subscriptionLogToEdit.value,
  });
  await fetchSubscriptionLogs();
}
</script>

<template>
  <h2>Логи подписок</h2>
  <div class="row g-2 mb-3">
    <div class="col"><strong>Всего логов:</strong> {{ stats.count || 0 }}</div>
    <div class="col"><strong>Первый:</strong> {{ stats.first_date || '—' }}</div>
    <div class="col"><strong>Последний:</strong> {{ stats.last_date || '—' }}</div>
  </div>

  <div class="mb-3" v-if="stats.by_status?.length">
    <strong>По статусам:</strong>
    <span v-for="s in stats.by_status" :key="s.status" class="me-3">
      {{ s.status }} — {{ s.count }}
    </span>
  </div>

  <div class="row g-2 mb-3">
    <div class="col-auto">
      <input class="form-control form-control-sm" v-model="filters.id" placeholder="№" />
    </div>
    <div class="col">
      <input class="form-control form-control-sm" v-model="filters.status" placeholder="Статус" />
    </div>
    <div class="col">
      <select class="form-select form-select-sm" v-model="filters.order">
        <option value="">Все заказы</option>
        <option :value="o.id" v-for="o in orders" :key="o.id">Заказ №{{ o.id }}</option>
      </select>
    </div>
    <div class="col-auto">
      <input type="date" class="form-control form-control-sm" v-model="filters.dateFrom" title="Дата с" />
    </div>
    <div class="col-auto">
      <input type="date" class="form-control form-control-sm" v-model="filters.dateTo" title="Дата по" />
    </div>
  </div>

  <form @submit.prevent.stop="onSubscriptionLogAdd" class="row g-2 mb-4">
    <div class="col">
      <div class="form-floating">
        <select class="form-select" v-model="subscriptionLogToAdd.order" required>
          <option :value="o.id" v-for="o in orders" :key="o.id">Заказ №{{ o.id }}</option>
        </select>
        <label for="floatingInput">Заказ</label>
      </div>
    </div>
    <div class="col">
      <div class="form-floating">
        <input type="text" class="form-control" v-model="subscriptionLogToAdd.status" required />
        <label for="floatingInput">Статус подписки</label>
      </div>
    </div>
    <div class="col">
      <div class="form-floating">
        <input type="date" class="form-control" v-model="subscriptionLogToAdd.date_order" required />
        <label for="floatingInput">Дата заказа</label>
      </div>
    </div>
    <div class="col-auto">
      <button class="btn btn-primary">
        Добавить
      </button>
    </div>
  </form>

  <div v-for="item in filteredSubscriptionLogs" class="student-item d-flex justify-content-between align-items-center border p-2 mb-2">
    <div>Лог №{{ item.id }} — {{ item.status }}</div>
    <div>Заказ №{{ item.order }}</div>
    <div>
      <button
        class="btn btn-success me-2"
        @click="onSubscriptionLogEditClick(item)"
        data-bs-toggle="modal"
        data-bs-target="#editSubscriptionLogModal"
      >
        <i class="bi bi-pen-fill"></i>
      </button>
      <button class="btn btn-danger" @click="onRemoveClick(item)">
        <i class="bi bi-x"></i>
      </button>
    </div>
  </div>

  <div class="modal fade" id="editSubscriptionLogModal" tabindex="-1">
    <div class="modal-dialog">
      <div class="modal-content">
        <div class="modal-header">
          <h1 class="modal-title fs-5">редактировать</h1>
          <button type="button" class="btn-close" data-bs-dismiss="modal" aria-label="Close"></button>
        </div>
        <div class="modal-body">
          <div class="form-floating mb-2">
            <select class="form-select" v-model="subscriptionLogToEdit.order">
              <option :value="o.id" v-for="o in orders" :key="o.id">Заказ №{{ o.id }}</option>
            </select>
            <label for="floatingInput">Заказ</label>
          </div>
          <div class="form-floating mb-2">
            <input type="text" class="form-control" v-model="subscriptionLogToEdit.status" />
            <label for="floatingInput">Статус подписки</label>
          </div>
          <div class="form-floating">
            <input type="date" class="form-control" v-model="subscriptionLogToEdit.date_order" />
            <label for="floatingInput">Дата заказа</label>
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
            @click="onUpdateSubscriptionLog"
          >
            Сохранить
          </button>
        </div>
      </div>
    </div>
  </div>
</template>