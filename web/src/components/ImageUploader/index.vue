<template>
  <div class="image-uploader">
    <input type="file" @change="handleFileChange" />
    <div v-if="previewUrl" class="preview">
      <img :src="previewUrl" alt="Preview" />
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue';

const emit = defineEmits(['upload']);

const previewUrl = ref(null);

const handleFileChange = (event) => {
  const file = event.target.files[0];
  if (file) {
    const reader = new FileReader();
    reader.onload = (e) => {
      previewUrl.value = e.target.result;
      emit('upload', file);
    };
    reader.readAsDataURL(file);
  }
};
</script>

<style scoped>
.image-uploader {
  display: flex;
  flex-direction: column;
  align-items: center;
}

.preview {
  margin-top: 10px;
  width: 200px;
  height: 200px;
  border: 1px solid #ccc;
  display: flex;
  align-items: center;
  justify-content: center;
  overflow: hidden;
}

.preview img {
  max-width: 100%;
  max-height: 100%;
}
</style>