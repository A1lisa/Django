<script setup>
import { onBeforeMount, ref, computed } from 'vue';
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

const albumProduct = ref({ photos: [] });
const productPhotosPictureRef = ref();
const productAlbumViewUrl = ref();



const albumUrls = computed(() => {
  const urls = [];
  if (albumProduct.value.image) urls.push(albumProduct.value.image);
  for (const p of albumProduct.value.photos || []) urls.push(p.image);
  return urls;
});

// порядковый номер текущего фото в альбоме
const albumIndex = computed(() => albumUrls.value.indexOf(productAlbumViewUrl.value));

function albumPrev() {
  if (albumIndex.value > 0) {
    productAlbumViewUrl.value = albumUrls.value[albumIndex.value - 1];
  }
}

function albumNext() {
  if (albumIndex.value < albumUrls.value.length - 1) {
    productAlbumViewUrl.value = albumUrls.value[albumIndex.value + 1];
  }
}




onBeforeMount(() => {
  fetchProducts();
  fetchFlowerCategories();
});

async function fetchProducts() {
  const r = await axios.get("/api/Product/");
  products.value = r.data;
  // если альбом открыт, обновляем его данные
  if (albumProduct.value.id) {
    const updated = r.data.find(p => p.id === albumProduct.value.id);
    if (updated) albumProduct.value = updated;
  }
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

  if (productsPictureRef.value.files[0]) {
    formData.append('image', productsPictureRef.value.files[0]);
  }

  formData.set('name', productToAdd.value.name);
  formData.set('price', productToAdd.value.price);
  formData.set('stock_quantity', productToAdd.value.stock_quantity);
  formData.set('description', productToAdd.value.description);
  formData.set('category', productToAdd.value.category);
  formData.set('in_stock', productToAdd.value.in_stock);
  formData.set('is_subscription', productToAdd.value.is_subscription);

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

// открываем альбом по клику на главное фото товара
function onProductAlbumClick(product) {
  albumProduct.value = { ...product };
  productAlbumViewUrl.value = product.image || null;
}

async function onProductPhotosAdd() {
  // загружаем каждый выбранный файл отдельным запросом
  for (const file of productPhotosPictureRef.value.files) {
    const formData = new FormData();
    formData.set('product', albumProduct.value.id);
    formData.append('image', file);
    await axios.post("/api/ProductPhoto/", formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    });
  }
  productPhotosPictureRef.value.value = '';
  await fetchProducts();
}

async function onProductPhotoRemoveClick(photo) {
  await axios.delete(`/api/ProductPhoto/${photo.id}/`);
  if (productAlbumViewUrl.value === photo.image) productAlbumViewUrl.value = null;
  await fetchProducts();
}

function onProductAlbumViewClick(url) {
  productAlbumViewUrl.value = url;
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
      <input class="form-control" type="file" ref="productsPictureRef" @change="productsAddPictureChange" />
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

  <div v-for="item in products" :key="item.id" class="student-item d-flex justify-content-between align-items-center border p-2 mb-2">
    <div>{{ item.name }} — {{ item.price }} ₽</div>
    <div>{{ categoriesById[item.category]?.name }}</div>
    <div v-show="item.image">
      <img
        :src="item.image"
        style="max-height: 60px; cursor: pointer;"
        @click="onProductAlbumClick(item)"
        data-bs-toggle="modal"
        data-bs-target="#productAlbumModal"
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
          <input class="form-control mb-2" type="file" ref="productsEditPictureRef" @change="productsEditPictureChange" />
          <img :src="productEditImageUrl" v-show="productEditImageUrl" style="max-height: 60px;" alt="" />
        </div>
        <div class="modal-footer">
          <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">
            Close
          </button>
          <button data-bs-dismiss="modal" type="button" class="btn btn-primary" @click="onUpdateProduct">
            Сохранить
          </button>
        </div>
      </div>
    </div>
  </div>

  <!-- модалка альбома -->
  <div class="modal fade" id="productAlbumModal" tabindex="-1">
    <div class="modal-dialog modal-lg">
      <div class="modal-content">
        <div class="modal-header">
          <h1 class="modal-title fs-5">Альбом: {{ albumProduct.name }}</h1>
          <button type="button" class="btn-close" data-bs-dismiss="modal" aria-label="Close"></button>
        </div>
        <div class="modal-body">
          <div class="mb-3">
            <input class="form-control" type="file" multiple accept="image/*" ref="productPhotosPictureRef" />
            <button type="button" class="btn btn-primary mt-2" @click="onProductPhotosAdd">
              Загрузить фото
            </button>
          </div>



          <div v-if="productAlbumViewUrl" class="d-flex align-items-center justify-content-center gap-2 mb-3">
            <button
              type="button"
              class="btn btn-outline-secondary"
              :disabled="albumIndex <= 0"
              @click="albumPrev"
            >
              <i class="bi bi-chevron-left"></i>
            </button>
            <img :src="productAlbumViewUrl" class="img-fluid" style="max-height: 400px;" alt="" />
            <button
              type="button"
              class="btn btn-outline-secondary"
              :disabled="albumIndex === albumUrls.length - 1"
              @click="albumNext"
            >
              <i class="bi bi-chevron-right"></i>
            </button>
          </div>



          <div class="row g-2">
            <div class="col-3" v-if="albumProduct.image">
              <img
                :src="albumProduct.image"
                class="img-fluid"
                style="cursor: pointer;"
                @click="onProductAlbumViewClick(albumProduct.image)"
                alt=""
              />
            </div>
            <div class="col-3 position-relative" v-for="photo in albumProduct.photos" :key="photo.id">
              <img
                :src="photo.image"
                class="img-fluid"
                style="cursor: pointer;"
                @click="onProductAlbumViewClick(photo.image)"
                alt=""
              />
              <button
                type="button"
                class="btn btn-sm btn-danger position-absolute top-0 end-0"
                @click="onProductPhotoRemoveClick(photo)"
              >
                ×
              </button>
            </div>
          </div>
          <div v-if="!albumProduct.image && !albumProduct.photos?.length" class="text-muted">
            Фото пока нет
          </div>
        </div>
        <div class="modal-footer">
          <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">
            Close
          </button>
        </div>
      </div>
    </div>
  </div>
</template>