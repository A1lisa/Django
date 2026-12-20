<script setup>
import { onBeforeMount, ref, computed} from 'vue';
import axios from 'axios';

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

async function onFlowerCategoryAdd() {
  const formData = new FormData();

  // вытаскиваем выбранный файл с формы через flowerCategoriesPictureRef.value.files
  if (flowerCategoriesPictureRef.value.files[0]) {
    formData.append('image', flowerCategoriesPictureRef.value.files[0]);
  }

  // явно привязываем поля из flowerCategoryToAdd
  formData.set('name', flowerCategoryToAdd.value.name);
  formData.set('season', flowerCategoryToAdd.value.season);
  formData.set('description', flowerCategoryToAdd.value.description);

  // указываем в заголовке, что отправляем данные с файлом
  await axios.post("/api/FlowerCategory/", formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  });
  await fetchFlowerCategories(); // переподтягиваю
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

  // файл отправляем только если выбрали новый, иначе картинка не меняется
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
    <div class="row g-2 mb-3">
      <div class="col"><strong>Всего категорий:</strong> {{ stats.count || 0 }}</div>
      <div class="col"><strong>С фото:</strong> {{ stats.with_image || 0 }}</div>
   </div>

    <div class="mb-3" v-if="stats.by_season?.length">
      <strong>По сезонам:</strong>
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
    <div class="col-auto">
      <select class="form-select form-select-sm" v-model="filters.image">
        <option value="">Все фото</option>
        <option value="yes">С фото</option>
        <option value="no">Без фото</option>
      </select>
    </div>
  </div>

  <form  @submit.prevent.stop="onFlowerCategoryAdd" class="row g-2 mb-4">
    <div class="col">
      <div class="form-floating">
        <input type="text" class="form-control" v-model="flowerCategoryToAdd.name" required />
        <label for="floatingInput">Название</label>
      </div>
    </div>
    <div class="col">
      <div class="form-floating">
        <input type="text" class="form-control" v-model="flowerCategoryToAdd.season" required />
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

  <div v-for="item in filteredFlowerCategories" class="student-item d-flex justify-content-between align-items-center border p-2 mb-2">
    <div>{{ item.name }} ({{ item.season }})</div>
    <div v-show="item.image">
      <img
        :src="item.image"
        style="max-height: 60px; cursor: pointer;"
        @click="onImageClick(item.image)"
        data-bs-toggle="modal"
        data-bs-target="#flowerCategoryImageModal"
      />
    </div>
    <div>
      <button
        class="btn btn-success me-2"
        @click="onFlowerCategoryEditClick(item)"
        data-bs-toggle="modal"
        data-bs-target="#editFlowerCategoryModal"
      >
        <i class="bi bi-pen-fill"></i>
      </button>
      <button class="btn btn-danger" @click="onRemoveClick(item)">
        <i class="bi bi-x"></i>
      </button>
    </div>
  </div>

  <!-- модалка редактирования -->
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

  <!-- модалка просмотра картинки -->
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