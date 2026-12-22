<script setup>
import { onBeforeMount, ref, computed} from 'vue';
import axios from 'axios';

import { storeToRefs } from 'pinia';
import useProfileStore from '@/stores/profileStore';

const seasonOptions = ['Весна', 'Лето', 'Осень', 'Зима', 'Круглый год']; 

const profileStore = useProfileStore();
const { canManage } = storeToRefs(profileStore);

const flowerCategories = ref([]);
const flowerCategoryToAdd = ref({});
const flowerCategoryToEdit = ref({});
const stats = ref({});

const flowerCategoriesPictureRef = ref();
const flowerCategoryAddImageUrl = ref();
const flowerCategoriesEditPictureRef = ref();
const flowerCategoryEditImageUrl = ref();
const flowerCategoryImageModalUrl = ref();

const filters = ref({
  name: '',
  season: '',
  image: '',
});



const seasons = computed(() => [
  ...new Set(flowerCategories.value.map(c => c.season).filter(Boolean)),
]);

const filteredFlowerCategories = computed(() => flowerCategories.value.filter(c => {
  const f = filters.value;

  if (f.name && !(c.name || '').toLowerCase().includes(f.name.toLowerCase())) return false;
  if (f.season && c.season !== f.season) return false;
  if (f.image === 'yes' && !c.image) return false;
  if (f.image === 'no' && c.image) return false;

  return true;
}));

async function fetchStats() {
  const r = await axios.get('/api/FlowerCategory/stats/');
  stats.value = r.data;
}

onBeforeMount(() => {
  fetchFlowerCategories();
});

async function fetchFlowerCategories() {
  const r = await axios.get("/api/FlowerCategory/");
  flowerCategories.value = r.data;

  await fetchStats();
}

async function flowerCategoriesAddPictureChange() {
  flowerCategoryAddImageUrl.value = URL.createObjectURL(flowerCategoriesPictureRef.value.files[0]);
}

async function flowerCategoriesEditPictureChange() {
  flowerCategoryEditImageUrl.value = URL.createObjectURL(flowerCategoriesEditPictureRef.value.files[0]);
}

const detailsCategory = ref({});
function onCategoryDetailsClick(category) {
  detailsCategory.value = { ...category };
}

async function onFlowerCategoryAdd() {
  const formData = new FormData();

  if (flowerCategoriesPictureRef.value.files[0]) {
    formData.append('image', flowerCategoriesPictureRef.value.files[0]);
  }

  formData.set('name', flowerCategoryToAdd.value.name);
  formData.set('season', flowerCategoryToAdd.value.season);
  formData.set('description', flowerCategoryToAdd.value.description);

  await axios.post("/api/FlowerCategory/", formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  });
  await fetchFlowerCategories();
}

async function onRemoveClick(flowerCategory) {
  await axios.delete(`/api/FlowerCategory/${flowerCategory.id}/`);
  await fetchFlowerCategories(); // переподтягиваю
}

async function onFlowerCategoryEditClick(flowerCategory) {
  flowerCategoryToEdit.value = { ...flowerCategory };
  flowerCategoryEditImageUrl.value = flowerCategory.image;
}

async function onUpdateFlowerCategory() {
  const formData = new FormData();

  if (flowerCategoriesEditPictureRef.value.files[0]) {
    formData.append('image', flowerCategoriesEditPictureRef.value.files[0]);
  }

  formData.set('name', flowerCategoryToEdit.value.name);
  formData.set('season', flowerCategoryToEdit.value.season);
  formData.set('description', flowerCategoryToEdit.value.description);

  await axios.put(`/api/FlowerCategory/${flowerCategoryToEdit.value.id}/`, formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  });
  await fetchFlowerCategories();
}

function onImageClick(url) {
  flowerCategoryImageModalUrl.value = url;
}
</script>

<template>
  <h2>Категории</h2>
    <div v-if="canManage" class="row g-2 mb-3">
      <div class="col"><strong>Всего категорий:</strong> {{ stats.count || 0 }}</div>
      <div class="col"><strong>С фото:</strong> {{ stats.with_image || 0 }}</div>
   </div>

    <div class="mb-3" v-if="canManage && stats.by_season?.length">
      <strong>По сезонам: </strong>
      <span v-for="s in stats.by_season" :key="s.season" class="me-3">
        {{ s.season || 'Не указан' }} — {{ s.count }}
      </span>
    </div>

    <div class="row g-2 mb-3">
    <div class="col">
      <input class="form-control form-control-sm" v-model="filters.name" placeholder="Название" />
    </div>
    <div class="col">
      <select class="form-select form-select-sm" v-model="filters.season">
        <option value="">Все сезоны</option>
        <option :value="s" v-for="s in seasons" :key="s">{{ s }}</option>
      </select>
    </div>
  </div>

  <form v-if="canManage" @submit.prevent.stop="onFlowerCategoryAdd" class="row g-2 mb-4">
    <div class="col">
      <div class="form-floating">
        <input type="text" class="form-control" v-model="flowerCategoryToAdd.name" required />
        <label for="floatingInput">Название</label>
      </div>
    </div>
    <div class="col">
      <div class="form-floating">
        <select class="form-select" v-model="flowerCategoryToAdd.season" required>
          <option value="" disabled>Выберите сезон</option>
          <option v-for="s in seasonOptions" :key="s" :value="s">{{ s }}</option>
        </select>
        <label for="floatingInput">Сезон</label>
      </div>
    </div>
    <div class="col">
      <div class="form-floating">
        <input type="text" class="form-control" v-model="flowerCategoryToAdd.description" required />
        <label for="floatingInput">Описание</label>
      </div>
    </div>
    <div class="col-auto">
      <input
        class="form-control"
        type="file"
        ref="flowerCategoriesPictureRef"
        @change="flowerCategoriesAddPictureChange"
      />
    </div>
    <div class="col-auto" v-show="flowerCategoryAddImageUrl">
      <img :src="flowerCategoryAddImageUrl" style="max-height: 60px;" alt="" />
    </div>
    <div class="col-auto">
      <button class="btn btn-primary">
        Добавить
      </button>
    </div>
  </form>

   <div
    v-for="item in filteredFlowerCategories"
    :key="item.id"
    class="d-flex justify-content-between align-items-start border rounded p-3 mb-2"
  >
    <div>
      <div class="fw-bold">{{ item.name }}</div>
      <div class="small text-muted">Сезон: {{ item.season }}</div>
      <button
        class="btn btn-link btn-sm p-0 mt-1"
        data-bs-toggle="modal"
        data-bs-target="#flowerCategoryDetailsModal"
        @click="onCategoryDetailsClick(item)"
      >Подробнее</button>
    </div>

    <div class="d-flex flex-column align-items-end gap-2">
      <img
        v-if="item.image"
        :src="item.image"
        style="width: 90px; height: 90px; object-fit: cover; cursor: pointer;"
        @click="onImageClick(item.image)"
        data-bs-toggle="modal"
        data-bs-target="#flowerCategoryImageModal"
      />

      <div v-if="canManage" class="d-flex gap-2">
        <button
          class="btn btn-success btn-sm"
          @click="onFlowerCategoryEditClick(item)"
          data-bs-toggle="modal"
          data-bs-target="#editFlowerCategoryModal"
        >
          <i class="bi bi-pen-fill"></i>
        </button>
        <button class="btn btn-danger btn-sm" @click="onRemoveClick(item)">
          <i class="bi bi-x"></i>
        </button>
      </div>
    </div>
  </div>

  <div class="modal fade" id="flowerCategoryDetailsModal" tabindex="-1">
    <div class="modal-dialog">
      <div class="modal-content">
        <div class="modal-header">
          <h1 class="modal-title fs-5">{{ detailsCategory.name }}</h1>
          <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
        </div>
        <div class="modal-body">
          <p class="mb-2"><strong>Сезон:</strong> {{ detailsCategory.season }}</p>
          <p class="mb-0" style="white-space: pre-line">{{ detailsCategory.description }}</p>
        </div>
        <div class="modal-footer">
          <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Закрыть</button>
        </div>
      </div>
    </div>
  </div>
  
  <div class="modal fade" id="editFlowerCategoryModal" tabindex="-1">
    <div class="modal-dialog">
      <div class="modal-content">
        <div class="modal-header">
          <h1 class="modal-title fs-5">редактировать</h1>
          <button type="button" class="btn-close" data-bs-dismiss="modal" aria-label="Close"></button>
        </div>
        <div class="modal-body">
          <div class="form-floating mb-2">
            <input type="text" class="form-control" v-model="flowerCategoryToEdit.name" />
            <label for="floatingInput">Название</label>
          </div>
          <div class="form-floating mb-2">
            <input type="text" class="form-control" v-model="flowerCategoryToEdit.season" />
            <label for="floatingInput">Сезон</label>
          </div>
          <div class="form-floating mb-2">
            <input type="text" class="form-control" v-model="flowerCategoryToEdit.description" />
            <label for="floatingInput">Описание</label>
          </div>
          <input
            class="form-control mb-2"
            type="file"
            ref="flowerCategoriesEditPictureRef"
            @change="flowerCategoriesEditPictureChange"
          />
          <img :src="flowerCategoryEditImageUrl" v-show="flowerCategoryEditImageUrl" style="max-height: 60px;" alt="" />
        </div>
        <div class="modal-footer">
          <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">
            Close
          </button>
          <button
            data-bs-dismiss="modal"
            type="button"
            class="btn btn-primary"
            @click="onUpdateFlowerCategory"
          >
            Сохранить
          </button>
        </div>
      </div>
    </div>
  </div>

  <div class="modal fade" id="flowerCategoryImageModal" tabindex="-1">
    <div class="modal-dialog modal-lg">
      <div class="modal-content">
        <div class="modal-body text-center">
          <img :src="flowerCategoryImageModalUrl" class="img-fluid" alt="" />
        </div>
      </div>
    </div>
  </div>
</template>