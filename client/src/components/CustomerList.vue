<script setup>
import { onBeforeMount, ref } from 'vue';
import axios from 'axios';

const customers = ref([]);
const customerToAdd = ref({});
const customerToEdit = ref({});


onBeforeMount(() => {
  fetchCustomers();
});

async function fetchCustomers() {
  const r = await axios.get("/api/Customer/");
  customers.value = r.data;
}

async function onCustomerAdd() {
  await axios.post("/api/Customer/", {
    ...customerToAdd.value,
  });
  await fetchCustomers(); // переподтягиваю
}

async function onRemoveClick(customer) {
  await axios.delete(`/api/Customer/${customer.id}/`);
  await fetchCustomers(); // переподтягиваю
}

async function onCustomerEditClick(customer) {
  customerToEdit.value = { ...customer };
}

async function onUpdateCustomer() {
  await axios.put(`/api/Customer/${customerToEdit.value.id}/`, {
    ...customerToEdit.value,
  });
  await fetchCustomers();
}
</script>

<template>
  <h2>Клиенты</h2>

  <form @submit.prevent.stop="onCustomerAdd" class="row g-2 mb-4">
    <div class="col">
      <div class="form-floating">
        <input type="text" class="form-control" v-model="customerToAdd.full_name" required />
        <label for="floatingInput">ФИО</label>
      </div>
    </div>
    <div class="col">
      <div class="form-floating">
        <input type="email" class="form-control" v-model="customerToAdd.email" required />
        <label for="floatingInput">Email</label>
      </div>
    </div>
    <div class="col">
      <div class="form-floating">
        <input type="text" class="form-control" v-model="customerToAdd.phone" required />
        <label for="floatingInput">Телефон</label>
      </div>
    </div>
    <div class="col">
      <div class="form-floating">
        <input type="text" class="form-control" v-model="customerToAdd.address" required />
        <label for="floatingInput">Адрес</label>
      </div>
    </div>
    <div class="col-auto">
      <button class="btn btn-primary">
        Добавить
      </button>
    </div>
  </form>

  <div v-for="item in customers" class="student-item d-flex justify-content-between align-items-center border p-2 mb-2">
    <div>{{ item.full_name }} ({{ item.email }})</div>
    <div>
      <button
        class="btn btn-success me-2"
        @click="onCustomerEditClick(item)"
        data-bs-toggle="modal"
        data-bs-target="#editCustomerModal"
      >
        <i class="bi bi-pen-fill"></i>
      </button>
      <button class="btn btn-danger" @click="onRemoveClick(item)">
        <i class="bi bi-x"></i>
      </button>
    </div>
  </div>

  <div class="modal fade" id="editCustomerModal" tabindex="-1">
    <div class="modal-dialog">
      <div class="modal-content">
        <div class="modal-header">
          <h1 class="modal-title fs-5">редактировать</h1>
          <button type="button" class="btn-close" data-bs-dismiss="modal" aria-label="Close"></button>
        </div>
        <div class="modal-body">
          <div class="form-floating mb-2">
            <input type="text" class="form-control" v-model="customerToEdit.full_name" />
            <label for="floatingInput">ФИО</label>
          </div>
          <div class="form-floating mb-2">
            <input type="email" class="form-control" v-model="customerToEdit.email" />
            <label for="floatingInput">Email</label>
          </div>
          <div class="form-floating mb-2">
            <input type="text" class="form-control" v-model="customerToEdit.phone" />
            <label for="floatingInput">Телефон</label>
          </div>
          <div class="form-floating">
            <input type="text" class="form-control" v-model="customerToEdit.address" />
            <label for="floatingInput">Адрес</label>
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
            @click="onUpdateCustomer"
          >
            Сохранить
          </button>
        </div>
      </div>
    </div>
  </div>
</template>