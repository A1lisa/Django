<script setup>
import { onBeforeMount, ref, computed } from 'vue';
import axios from 'axios';

const orders = ref([]);
const orderToAdd = ref({});
const orderToEdit = ref({});
const users = ref([]);
const selectedUser = ref("");
const stats = ref({});

const filters = ref({
  id: '',
  status: '',
  delivery_address: '',
  delivery_phone: '',
});

const filteredOrders = computed(() => orders.value.filter(o => {
  const f = filters.value;

  if (f.id && !String(o.id).includes(f.id)) return false;
  if (f.status && !(o.status || '').toLowerCase().includes(f.status.toLowerCase())) return false;
  if (f.delivery_address && !(o.delivery_address || '').toLowerCase().includes(f.delivery_address.toLowerCase())) return false;
  if (f.delivery_phone && !(o.delivery_phone || '').toLowerCase().includes(f.delivery_phone.toLowerCase())) return false;

  return true;
}));

async function fetchStats() {
  const r = await axios.get('/api/Order/stats/');
  stats.value = r.data;
}

onBeforeMount(async () => {
  const r = await axios.get("/api/profile/users/");
  users.value = r.data;          // для не-суперюзера придёт []
  await fetchOrders();
});

async function fetchOrders() {
  const params = selectedUser.value ? { user: selectedUser.value } : {};
  const r = await axios.get("/api/Order/", { params });
  orders.value = r.data;
  await fetchStats();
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
  await fetchOrders();
}

async function onRemoveClick(order) {
  await axios.delete(`/api/Order/${order.id}/`);
  await fetchOrders();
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
  <div class="row g-2 mb-3">
    <div class="col"><strong>Всего заказов:</strong> {{ stats.count || 0 }}</div>
    <div class="col"><strong>Сумма:</strong> {{ Number(stats.total_amount || 0).toFixed(2) }} ₽</div>
    <div class="col"><strong>Средний чек:</strong> {{ Number(stats.avg_amount || 0).toFixed(2) }} ₽</div>
    <div class="col"><strong>Мин. заказ:</strong> {{ Number(stats.min_amount || 0).toFixed(2) }} ₽</div>
    <div class="col"><strong>Макс. заказ:</strong> {{ Number(stats.max_amount || 0).toFixed(2) }} ₽</div>
    <div class="col"><strong>Подписок:</strong> {{ stats.subscriptions || 0 }}</div>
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
      <input class="form-control form-control-sm" v-model="filters.delivery_address" placeholder="Адрес доставки" />
    </div>
    <div class="col">
      <input class="form-control form-control-sm" v-model="filters.delivery_phone" placeholder="Телефон" />
    </div>
  </div>

  <div v-if="users.length" class="mb-3">
    <label class="form-label">Пользователь</label>
    <select class="form-select" v-model="selectedUser" @change="fetchOrders">
      <option value="">Все пользователи</option>
      <option v-for="u in users" :key="u.id" :value="u.id">
        {{ u.username }}
      </option>
    </select>
  </div>

  <form @submit.prevent.stop="onOrderAdd" class="row g-2 mb-4">
    <div class="col">
      <div class="form-floating">
        <input type="text" class="form-control" v-model="orderToAdd.status" required />
        <label for="floatingInput">Статус</label>
      </div>
    </div>
    <div class="col">
      <div class="form-floating">
        <input type="text" class="form-control" v-model="orderToAdd.delivery_address" />
        <label for="floatingInput">Адрес доставки</label>
      </div>
    </div>
    <div class="col">
      <div class="form-floating">
        <input type="text" class="form-control" v-model="orderToAdd.delivery_phone" />
        <label for="floatingInput">Телефон получателя</label>
      </div>
    </div>
    <div class="col-auto">
      <button class="btn btn-primary">
        Добавить
      </button>
    </div>
  </form>

  <div v-for="item in filteredOrders" class="student-item d-flex justify-content-between align-items-center border p-2 mb-2">
    <div>Заказ №{{ item.id }} — {{ item.status }}</div>
    <div>{{ item.delivery_address || 'адрес не указан' }}</div>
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
            <input type="text" class="form-control" v-model="orderToEdit.status" />
            <label for="floatingInput">Статус</label>
          </div>
          <div class="form-floating mb-2">
            <input type="text" class="form-control" v-model="orderToEdit.delivery_address" />
            <label for="floatingInput">Адрес доставки</label>
          </div>
          <div class="form-floating">
            <input type="text" class="form-control" v-model="orderToEdit.delivery_phone" />
            <label for="floatingInput">Телефон получателя</label>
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