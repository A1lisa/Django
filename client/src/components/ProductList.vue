<script setup>
import { onBeforeMount, ref } from 'vue';
import axios from 'axios';

const products = ref([]);
const flowerCategories = ref([]);
const categoriesById = ref({});
const productToAdd = ref({ in_stock: true, is_subscription: false });
const productToEdit = ref({});

const productsPictureRef = ref();
const productAddImageUrl = ref();
const productsEditPictureRef = ref();
const productEditImageUrl = ref();
const productImageModalUrl = ref();

onBeforeMount(() => {
  fetchProducts();
  fetchFlowerCategories();
});

async function fetchProducts() {
  const r = await axios.get("/api/Product/");
  products.value = r.data;
}

async function fetchFlowerCategories() {
  const r = await axios.get("/api/FlowerCategory/");
  flowerCategories.value = r.data;
  categoriesById.value = Object.fromEntries(r.data.map(c => [c.id, c]));
}

async function productsAddPictureChange() {
  productAddImageUrl.value = URL.createObjectURL(productsPictureRef.value.files[0]);
}

async function productsEditPictureChange() {
  productEditImageUrl.value = URL.createObjectURL(productsEditPictureRef.value.files[0]);
}

async function onProductAdd() {
  const formData = new FormData();

  // вытаскиваем выбранный файл с формы через productsPictureRef.value.files
  if (productsPictureRef.value.files[0]) {
    formData.append('image', productsPictureRef.value.files[0]);
  }

  // явно привязываем поля из productToAdd
  formData.set('name', productToAdd.value.name);
  formData.set('price', productToAdd.value.price);
  formData.set('stock_quantity', productToAdd.value.stock_quantity);
  formData.set('description', productToAdd.value.description);
  formData.set('category', productToAdd.value.category);
  formData.set('in_stock', productToAdd.value.in_stock);
  formData.set('is_subscription', productToAdd.value.is_subscription);

  // указываем в заголовке, что отправляем данные с файлом
  await axios.post("/api/Product/", formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  });
  await fetchProducts(); // переподтягиваю
}

async function onRemoveClick(product) {
  await axios.delete(`/api/Product/${product.id}/`);
  await fetchProducts(); // переподтягиваю
}

async function onProductEditClick(product) {
  productToEdit.value = { ...product };
  productEditImageUrl.value = product.image;
}

async function onUpdateProduct() {
  const formData = new FormData();

  // файл отправляем только если выбрали новый, иначе картинка не меняется
  if (productsEditPictureRef.value.files[0]) {
    formData.append('image', productsEditPictureRef.value.files[0]);
  }

  formData.set('name', productToEdit.value.name);
  formData.set('price', productToEdit.value.price);
  formData.set('stock_quantity', productToEdit.value.stock_quantity);
  formData.set('description', productToEdit.value.description);
  formData.set('category', productToEdit.value.category);
  formData.set('in_stock', productToEdit.value.in_stock);
  formData.set('is_subscription', productToEdit.value.is_subscription);

  await axios.put(`/api/Product/${productToEdit.value.id}/`, formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  });
  await fetchProducts();
}

function onImageClick(url) {
  productImageModalUrl.value = url;
}
</script>

<template>
  <h2>Товары</h2>

  <form @submit.prevent.stop="onProductAdd" class="row g-2 mb-4">
    <div class="col">
      <div class="form-floating">
        <input type="text" class="form-control" v-model="productToAdd.name" required />
        <label for="floatingInput">Название</label>
      </div>
    </div>
    <div class="col">
      <div class="form-floating">
        <input type="number" step="0.01" class="form-control" v-model="productToAdd.price" required />
        <label for="floatingInput">Цена</label>
      </div>
    </div>
    <div class="col">
      <div class="form-floating">
        <input type="number" class="form-control" v-model="productToAdd.stock_quantity" required />
        <label for="floatingInput">Количество</label>
      </div>
    </div>
    <div class="col">
      <div class="form-floating">
        <input type="text" class="form-control" v-model="productToAdd.description" required />
        <label for="floatingInput">Описание</label>
      </div>
    </div>
    <div class="col-auto">
      <div class="form-floating">
        <select class="form-select" v-model="productToAdd.category" required>
          <option :value="c.id" v-for="c in flowerCategories" :key="c.id">{{ c.name }}</option>
        </select>
        <label for="floatingInput">Категория</label>
      </div>
    </div>
    <div class="col-auto">
      <input
        class="form-control"
        type="file"
        ref="productsPictureRef"
        @change="productsAddPictureChange"
      />
    </div>
    <div class="col-auto" v-show="productAddImageUrl">
      <img :src="productAddImageUrl" style="max-height: 60px;" alt="" />
    </div>
    <div class="col-auto">
      <button class="btn btn-primary">
        Добавить
      </button>
    </div>
  </form>

  <div v-for="item in products" class="student-item d-flex justify-content-between align-items-center border p-2 mb-2">
    <div>{{ item.name }} — {{ item.price }} ₽</div>
    <div>{{ categoriesById[item.category]?.name }}</div>
    <div v-show="item.image">
      <img
        :src="item.image"
        style="max-height: 60px; cursor: pointer;"
        @click="onImageClick(item.image)"
        data-bs-toggle="modal"
        data-bs-target="#productImageModal"
      />
    </div>
    <div>
      <button
        class="btn btn-success me-2"
        @click="onProductEditClick(item)"
        data-bs-toggle="modal"
        data-bs-target="#editProductModal"
      >
        <i class="bi bi-pen-fill"></i>
      </button>
      <button class="btn btn-danger" @click="onRemoveClick(item)">
        <i class="bi bi-x"></i>
      </button>
    </div>
  </div>

  <!-- модалка редактирования -->
  <div class="modal fade" id="editProductModal" tabindex="-1">
    <div class="modal-dialog">
      <div class="modal-content">
        <div class="modal-header">
          <h1 class="modal-title fs-5">редактировать</h1>
          <button type="button" class="btn-close" data-bs-dismiss="modal" aria-label="Close"></button>
        </div>
        <div class="modal-body">
          <div class="form-floating mb-2">
            <input type="text" class="form-control" v-model="productToEdit.name" />
            <label for="floatingInput">Название</label>
          </div>
          <div class="form-floating mb-2">
            <input type="number" step="0.01" class="form-control" v-model="productToEdit.price" />
            <label for="floatingInput">Цена</label>
          </div>
          <div class="form-floating mb-2">
            <input type="number" class="form-control" v-model="productToEdit.stock_quantity" />
            <label for="floatingInput">Количество</label>
          </div>
          <div class="form-floating mb-2">
            <input type="text" class="form-control" v-model="productToEdit.description" />
            <label for="floatingInput">Описание</label>
          </div>
          <div class="form-floating mb-2">
            <select class="form-select" v-model="productToEdit.category">
              <option :value="c.id" v-for="c in flowerCategories" :key="c.id">{{ c.name }}</option>
            </select>
            <label for="floatingInput">Категория</label>
          </div>
          <input
            class="form-control mb-2"
            type="file"
            ref="productsEditPictureRef"
            @change="productsEditPictureChange"
          />
          <img :src="productEditImageUrl" v-show="productEditImageUrl" style="max-height: 60px;" alt="" />
        </div>
        <div class="modal-footer">
          <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">
            Close
          </button>
          <button
            data-bs-dismiss="modal"
            type="button"
            class="btn btn-primary"
            @click="onUpdateProduct"
          >
            Сохранить
          </button>
        </div>
      </div>
    </div>
  </div>

  <!-- модалка просмотра картинки -->
  <div class="modal fade" id="productImageModal" tabindex="-1">
    <div class="modal-dialog modal-lg">
      <div class="modal-content">
        <div class="modal-body text-center">
          <img :src="productImageModalUrl" class="img-fluid" alt="" />
        </div>
      </div>
    </div>
  </div>
</template>