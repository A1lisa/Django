<script setup>
import { onBeforeMount, ref, computed } from 'vue';
import axios from 'axios';
import { storeToRefs } from 'pinia';
import useProfileStore from '@/stores/profileStore';

const profileStore = useProfileStore();
const { canManage, isCustomer } = storeToRefs(profileStore);

const products = ref([]);
const flowerCategories = ref([]);
const categoriesById = ref({});
const pictures = ref([]);
const stats = ref({});

const productToAdd = ref({ in_stock: true, is_subscription: false });
const productToEdit = ref({});

const productsPictureRef = ref();
const productAddImageUrl = ref();
const productsEditPictureRef = ref();
const productEditImageUrl = ref();

const albumProduct = ref({ images: [] });
const productPhotosPictureRef = ref();
const productAlbumViewUrl = ref(null);

const albumNewImages = ref([]);

const filters = ref({
  name: '',
  category: '',
  priceFrom: '',
  priceTo: '',
  image: '',
});

const filteredProducts = computed(() => {
  return products.value.filter(p => {
    const f = filters.value;

    if (f.name && !(p.name || '').toLowerCase().includes(f.name.toLowerCase())) return false;
    if (f.category && String(p.category) !== String(f.category)) return false;
    if (f.priceFrom !== '' && Number(p.price) < Number(f.priceFrom)) return false;
    if (f.priceTo !== '' && Number(p.price) > Number(f.priceTo)) return false;
    if (f.image === 'yes' && !p.image && !(p.images?.length)) return false;
    if (f.image === 'no' && (p.image || p.images?.length)) return false;

    return true;
  });
});

const albumUrls = computed(() => {
  const list = [];

  if (albumProduct.value.image) {
    list.push({
      type: 'main',
      url: albumProduct.value.image,
      id: null,
      old: true,
    });
  }

  for (const img of albumProduct.value.images || []) {
    if (img && img.image) {
      list.push({
        type: 'photo',
        url: img.image,
        id: img.id,
        old: false,
      });
    }
  }

  return list;
});

const albumIndex = computed(() => {
  return albumUrls.value.findIndex(item => item.url === productAlbumViewUrl.value);
});

function albumPrev() {
  if (albumIndex.value > 0) {
    productAlbumViewUrl.value = albumUrls.value[albumIndex.value - 1].url;
  }
}

function albumNext() {
  if (albumIndex.value < albumUrls.value.length - 1) {
    productAlbumViewUrl.value = albumUrls.value[albumIndex.value + 1].url;
  }
}


async function fetchPictures() {
  const r = await axios.get('/api/Picture/');
  pictures.value = r.data;
}

async function fetchProducts() {
  await fetchPictures();

  const r = await axios.get('/api/Product/');

  products.value = r.data.map(product => {
    const images = (product.images || [])
      .map(idOrObj => {
        if (typeof idOrObj === 'object') return idOrObj;
        return pictures.value.find(p => p.id === idOrObj);
      })
      .filter(Boolean);

    return {
      ...product,
      images,
    };
  });

  if (albumProduct.value.id) {
    const updated = products.value.find(p => p.id === albumProduct.value.id);
    if (updated) {
      albumProduct.value = { ...updated };
    }
  }
  
  await fetchStats();
}

async function fetchFlowerCategories() {
  const r = await axios.get('/api/FlowerCategory/');
  flowerCategories.value = r.data;
  categoriesById.value = Object.fromEntries(r.data.map(c => [c.id, c]));
}

async function fetchStats() {
  const r = await axios.get('/api/Product/stats/');
  stats.value = r.data;
}

onBeforeMount(() => {
  fetchProducts();
  fetchFlowerCategories();
});


function productsAddPictureChange() {
  if (productsPictureRef.value.files[0]) {
    productAddImageUrl.value = URL.createObjectURL(productsPictureRef.value.files[0]);
  }
}

const detailsProduct = ref({});
function onProductDetailsClick(product) {
  detailsProduct.value = { ...product };
}

async function onAddToCart(product) {
  try {
    await axios.post('/api/Order/cart-add/', { product: product.id });
  } catch (e) {
    alert(e.response?.data?.detail || 'Не удалось добавить в корзину');
  }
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

  await axios.post('/api/Product/', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  });

  productToAdd.value = { in_stock: true, is_subscription: false };
  productAddImageUrl.value = null;
  if (productsPictureRef.value) productsPictureRef.value.value = '';

  await fetchProducts();
}


function onProductEditClick(product) {
  productToEdit.value = { ...product };
  productEditImageUrl.value = product.image;
}

function productsEditPictureChange() {
  if (productsEditPictureRef.value.files[0]) {
    productEditImageUrl.value = URL.createObjectURL(productsEditPictureRef.value.files[0]);
  }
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

async function onRemoveClick(product) {
  await axios.delete(`/api/Product/${product.id}/`);
  await fetchProducts();
}


function onProductAlbumClick(product) {
  albumProduct.value = {
    ...product,
    images: [...(product.images || [])],
  };
  albumNewImages.value = [];
  productAlbumViewUrl.value = product.image || product.images?.[0]?.image || null;
}

function onAlbumFilesChange() {
  const files = Array.from(productPhotosPictureRef.value.files || []);
  for (const file of files) {
    albumNewImages.value.push({
      file,
      url: URL.createObjectURL(file),
    });
  }
  productPhotosPictureRef.value.value = '';
}

function removeNewAlbumImage(index) {
  URL.revokeObjectURL(albumNewImages.value[index].url);
  albumNewImages.value.splice(index, 1);
}

async function uploadNewPictures(files) {
  const ids = [];
  for (const item of files) {
    const formData = new FormData();
    formData.append('image', item.file);
    const r = await axios.post('/api/Picture/', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    });
    ids.push(r.data.id);
  }
  return ids;
}

async function onProductPhotosAdd() {
  if (!albumNewImages.value.length) return;

  const newIds = await uploadNewPictures(albumNewImages.value);

  const currentIds = (albumProduct.value.images || []).map(img => img.id);

  const allIds = [...currentIds, ...newIds];

  await axios.patch(`/api/Product/${albumProduct.value.id}/`, {
    images: allIds,
  });

  for (const item of albumNewImages.value) {
    URL.revokeObjectURL(item.url);
  }
  albumNewImages.value = [];

  await fetchProducts();
}

async function onProductPhotoRemoveClick(photo) {
  await axios.delete(`/api/Picture/${photo.id}/`);

  const currentIds = (albumProduct.value.images || [])
    .filter(img => img.id !== photo.id)
    .map(img => img.id);

  await axios.patch(`/api/Product/${albumProduct.value.id}/`, {
    images: currentIds,
  });

  if (productAlbumViewUrl.value === photo.image) {
    productAlbumViewUrl.value = null;
  }

  await fetchProducts();
}

async function onMainImageRemove() {
  if (!albumProduct.value.id) return;

  await axios.post(`/api/Product/${albumProduct.value.id}/clear-image/`);

  albumProduct.value.image = null;

  if (productAlbumViewUrl.value && !albumUrls.value.some(u => u.url === productAlbumViewUrl.value)) {
    productAlbumViewUrl.value = albumUrls.value[0]?.url || null;
  }

  await fetchProducts();
}

function onProductAlbumViewClick(url) {
  productAlbumViewUrl.value = url;
}
</script>

<template>
  <h2>Товары</h2>

    <div v-if="canManage" class="row g-2 mb-3">
    <div class="col"><strong>Всего товаров:</strong> {{ stats.count || 0 }}</div>
    <div class="col"><strong>Средняя цена:</strong> {{ Number(stats.avg_price || 0).toFixed(2) }} ₽</div>
    <div class="col"><strong>Мин. цена:</strong> {{ Number(stats.min_price || 0).toFixed(2) }} ₽</div>
    <div class="col"><strong>Макс. цена:</strong> {{ Number(stats.max_price || 0).toFixed(2) }} ₽</div>
    <div class="col"><strong>На складе:</strong> {{ stats.total_stock || 0 }}</div>
    <div class="col"><strong>В наличии:</strong> {{ stats.in_stock || 0 }}</div>
    <div class="col"><strong>С фото:</strong> {{ stats.with_image || 0 }}</div>
  </div>


  <a  v-if="canManage" href="/api/Product/generate-excel/">Скачать excel</a>

  <div class="row g-2 mb-3">
    <div class="col">
      <input class="form-control form-control-sm" v-model="filters.name" placeholder="Название" />
    </div>
    <div class="col">
      <select class="form-select form-select-sm" v-model="filters.category">
        <option value="">Все категории</option>
        <option :value="c.id" v-for="c in flowerCategories" :key="c.id">{{ c.name }}</option>
      </select>
    </div>
    <div class="col-auto">
      <input type="number" class="form-control form-control-sm" v-model="filters.priceFrom" placeholder="Цена от" />
    </div>
    <div class="col-auto">
      <input type="number" class="form-control form-control-sm" v-model="filters.priceTo" placeholder="Цена до" />
    </div>
  </div>

  <form v-if="canManage" @submit.prevent.stop="onProductAdd" class="row g-2 mb-4" >
    <div class="col">
      <div class="form-floating">
        <input type="text" class="form-control" v-model="productToAdd.name" required />
        <label>Название</label>
      </div>
    </div>
    <div class="col">
      <div class="form-floating">
        <input type="number" step="0.01" class="form-control" v-model="productToAdd.price" required />
        <label>Цена</label>
      </div>
    </div>
    <div class="col">
      <div class="form-floating">
        <input type="number" class="form-control" v-model="productToAdd.stock_quantity" required />
        <label>Количество</label>
      </div>
    </div>
    <div class="col">
      <div class="form-floating">
        <input type="text" class="form-control" v-model="productToAdd.description" required />
        <label>Описание</label>
      </div>
    </div>
    <div class="col-auto">
      <div class="form-floating">
        <select class="form-select" v-model="productToAdd.category" required>
          <option :value="c.id" v-for="c in flowerCategories" :key="c.id">{{ c.name }}</option>
        </select>
        <label>Категория</label>
      </div>
    </div>
    <div class="col-auto">
      <input class="form-control" type="file" ref="productsPictureRef" @change="productsAddPictureChange" accept="image/*" />
    </div>
    <div class="col-auto" v-show="productAddImageUrl">
      <img :src="productAddImageUrl" style="max-height: 60px;" />
    </div>
    <div class="col-auto">
      <button class="btn btn-primary">Добавить</button>
    </div>
  </form>

    <div
    v-for="item in filteredProducts"
    :key="item.id"
    class="d-flex justify-content-between align-items-start border rounded p-3 mb-2"
  >
    <div>
      <div class="fw-bold">{{ item.name }}</div>
      <div>{{ item.price }} ₽</div>
      <div class="small text-muted">{{ categoriesById[item.category]?.name }}</div>
      <div class="small" :class="item.stock_quantity > 0 ? 'text-success' : 'text-danger'">
        {{ item.stock_quantity > 0 ? 'В наличии: ' + item.stock_quantity : 'Нет в наличии' }}
      </div>
      <button
        class="btn btn-link btn-sm p-0 mt-1"
        data-bs-toggle="modal"
        data-bs-target="#productDetailsModal"
        @click="onProductDetailsClick(item)"
      >Подробнее</button>
    </div>

    <div class="d-flex flex-column align-items-end gap-2">
      <img
        v-if="item.image || item.images?.length"
        :src="item.image || item.images[0]?.image"
        style="width: 90px; height: 90px; object-fit: cover; cursor: pointer;"
        @click="onProductAlbumClick(item)"
        data-bs-toggle="modal"
        data-bs-target="#productAlbumModal"
      />
      <div v-else class="text-muted small">Нет фото</div>

      <div v-if="canManage" class="d-flex gap-2">
        <button
          class="btn btn-success btn-sm"
          @click="onProductEditClick(item)"
          data-bs-toggle="modal"
          data-bs-target="#editProductModal"
        >
          <i class="bi bi-pen-fill"></i>
        </button>
        <button class="btn btn-danger btn-sm" @click="onRemoveClick(item)">
          <i class="bi bi-x"></i>
        </button>
      </div>
      <button v-else-if="isCustomer" class="btn btn-primary btn-sm" @click="onAddToCart(item)">
        <i class="bi bi-cart-plus"></i> В корзину
      </button>
    </div>
  </div>

  <div class="modal fade" id="productDetailsModal" tabindex="-1">
    <div class="modal-dialog">
      <div class="modal-content">
        <div class="modal-header">
          <h1 class="modal-title fs-5">{{ detailsProduct.name }}</h1>
          <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
        </div>
        <div class="modal-body">
          <p class="mb-2"><strong>Цена:</strong> {{ detailsProduct.price }} ₽</p>
          <p class="mb-2"><strong>Категория:</strong> {{ categoriesById[detailsProduct.category]?.name }}</p>
          <p class="mb-2">
            <strong>Наличие:</strong>
            {{ detailsProduct.stock_quantity > 0 ? detailsProduct.stock_quantity : 'нет в наличии' }}
          </p>
          <p class="mb-0" style="white-space: pre-line">{{ detailsProduct.description }}</p>
        </div>
        <div class="modal-footer">
          <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Закрыть</button>
        </div>
      </div>
    </div>
  </div>

  <div class="modal fade" id="editProductModal" tabindex="-1">
    <div class="modal-dialog">
      <div class="modal-content">
        <div class="modal-header">
          <h1 class="modal-title fs-5">Редактировать</h1>
          <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
        </div>
        <div class="modal-body">
          <div class="form-floating mb-2">
            <input type="text" class="form-control" v-model="productToEdit.name" />
            <label>Название</label>
          </div>
          <div class="form-floating mb-2">
            <input type="number" step="0.01" class="form-control" v-model="productToEdit.price" />
            <label>Цена</label>
          </div>
          <div class="form-floating mb-2">
            <input type="number" class="form-control" v-model="productToEdit.stock_quantity" />
            <label>Количество</label>
          </div>
          <div class="form-floating mb-2">
            <input type="text" class="form-control" v-model="productToEdit.description" />
            <label>Описание</label>
          </div>
          <div class="form-floating mb-2">
            <select class="form-select" v-model="productToEdit.category">
              <option :value="c.id" v-for="c in flowerCategories" :key="c.id">{{ c.name }}</option>
            </select>
            <label>Категория</label>
          </div>

          <input
            class="form-control mb-2"
            type="file"
            ref="productsEditPictureRef"
            @change="productsEditPictureChange"
            accept="image/*"
          />
          <img :src="productEditImageUrl" v-show="productEditImageUrl" style="max-height: 60px;" />
        </div>
        <div class="modal-footer">
          <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Закрыть</button>
          <button type="button" class="btn btn-primary" data-bs-dismiss="modal" @click="onUpdateProduct">
            Сохранить
          </button>
        </div>
      </div>
    </div>
  </div>

  <div class="modal fade" id="productAlbumModal" tabindex="-1">
    <div class="modal-dialog modal-lg">
      <div class="modal-content">
        <div class="modal-header">
          <h1 class="modal-title fs-5">Альбом: {{ albumProduct.name }}</h1>
          <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
        </div>

        <div class="modal-body">
          <div v-if="canManage" class="mb-3">
            <input
              class="form-control"
              type="file"
              multiple
              accept="image/*"
              ref="productPhotosPictureRef"
              @change="onAlbumFilesChange"
            />
            <div class="d-flex flex-wrap gap-2 mt-2">
              <div v-for="(img, idx) in albumNewImages" :key="img.url" class="position-relative">
                <img :src="img.url" style="max-height: 80px;" />
                <button
                  type="button"
                  class="btn btn-sm btn-danger position-absolute top-0 end-0"
                  @click="removeNewAlbumImage(idx)"
                >×</button>
              </div>
            </div>
            <button
              type="button"
              class="btn btn-primary mt-2"
              :disabled="!albumNewImages.length"
              @click="onProductPhotosAdd"
            >
              Загрузить выбранные фото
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

            <img :src="productAlbumViewUrl" class="img-fluid" style="max-height: 400px;" />

            <button
              type="button"
              class="btn btn-outline-secondary"
              :disabled="albumIndex >= albumUrls.length - 1"
              @click="albumNext"
            >
              <i class="bi bi-chevron-right"></i>
            </button>
          </div>

          <div class="row g-2">
            <div class="col-3 position-relative" v-if="albumProduct.image">
              <img
                :src="albumProduct.image"
                class="img-fluid"
                style="cursor: pointer; border: 2px solid #0d6efd;"
                @click="onProductAlbumViewClick(albumProduct.image)"
              />
              <button v-if="canManage"
                type="button"
                class="btn btn-sm btn-danger position-absolute top-0 end-0"
                @click="onMainImageRemove"
              >×</button>
              <small class="text-muted d-block text-center">Главное</small>
            </div>

            <div
              class="col-3 position-relative"
              v-for="photo in albumProduct.images"
              :key="photo.id"
            >
              <img
                :src="photo.image"
                class="img-fluid"
                style="cursor: pointer;"
                @click="onProductAlbumViewClick(photo.image)"
              />
              <button v-if="canManage"
                type="button"
                class="btn btn-sm btn-danger position-absolute top-0 end-0"
                @click="onProductPhotoRemoveClick(photo)"
              >×</button>
            </div>
          </div>

          <div v-if="!albumProduct.image && !albumProduct.images?.length" class="text-muted mt-3">
            Фото пока нет
          </div>
        </div>

        <div class="modal-footer">
          <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Закрыть</button>
        </div>
      </div>
    </div>
  </div>
</template>