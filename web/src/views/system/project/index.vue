<template>
  <div class="project layout-pd">
    <el-row>
      <!-- 项目信息展示 -->
<el-col :xs="24" :sm="16">
  <el-card shadow="hover" header="项目信息">
    <div class="project-information">
      <div class="project-information-left">
        <!-- 这里展示上传的图片 -->
        <div v-if="project.bridge_image" class="project-image-display">
          <img :src="getImageUrl(project.bridge_image)" :key="refreshImageKey" alt="项目图片" class="project-image" />
        </div>
        <div v-else class="project-image-placeholder">
          <span>无项目图片</span>
        </div>
      </div>
      <div class="project-information-right">
        <el-row>
          <el-col :span="24" class="project-title mb18">
            {{ project.name }} - {{ getStatusText(project.status) }}
          </el-col>
          <el-col :span="24" class="project-item mb6">
            <div class="project-item-label">最后更新：</div>
            <div class="project-item-value">{{ formatUpdateTime }}</div>
          </el-col>
          <el-col :span="24" class="project-item mb6">
            <div class="project-item-label">项目简介：</div>
            <div class="project-item-value">{{ project.description }}</div>
          </el-col>
          <el-col :span="24">
            <el-row>
              <!-- 项目地址和经纬度在同一行 -->
              <el-col :xs="24" :sm="12" class="project-item mb6">
                <div class="project-item-label">项目地址：</div>
                <div class="project-item-value">{{ project.address }}</div>
              </el-col>
              <el-col :xs="24" :sm="12" class="project-item mb6">
                <div class="project-item-label">经纬度：</div>
                <div class="project-item-value">{{ project.longitude }}, {{ project.latitude }}</div>
              </el-col>
            </el-row>
          </el-col>
        </el-row>
      </div>
    </div>
  </el-card>
</el-col>

      <!-- 项目统计 -->
      <el-col :xs="24" :sm="8" class="pl15 project-info">
        <el-card shadow="hover" header="项目统计">
          <ul class="project-stats">
            <li class="project-stat-item">
              <span class="label">车道类型</span>
              <span class="value">{{ getLaneTypeText(project.lane_type) }}</span>
            </li>
            <li class="project-stat-item">
              <span class="label">设计速度</span>
              <span class="value">{{ project.design_speed }} km/h</span>
            </li>
            <li class="project-stat-item">
              <span class="label">大桥全长</span>
              <span class="value">{{ project.total_length }} 米</span>
            </li>
            <li class="project-stat-item">
              <span class="label">跨越龙江桥体长</span>
              <span class="value">{{ project.river_length }} 米</span>
            </li>
          </ul>
        </el-card>
      </el-col>

      <!-- 项目信息编辑 -->
      <el-col :span="24">
        <el-card shadow="hover" class="mt15 project-edit" header="编辑项目信息">
          <el-form
            :model="project"
            ref="projectFormRef"
            :rules="rules"
            label-width="120px"
            class="project-form"
          >
            <el-row :gutter="20">
              <el-col :xs="24" :sm="12">
                <el-form-item label="项目名称" prop="name">
                  <el-input v-model="project.name" placeholder="项目名称" />
                </el-form-item>
                <el-form-item label="项目状态" prop="status">
                  <el-select v-model="project.status" placeholder="请选择状态">
                    <el-option
                      v-for="item in statusOptions"
                      :key="item.value"
                      :label="item.label"
                      :value="item.value"
                    />
                  </el-select>
                </el-form-item>
                <el-form-item label="经纬度" required>
                  <el-col :span="11">
                    <el-form-item prop="longitude">
                      <el-input v-model.number="project.longitude" placeholder="经度" />
                    </el-form-item>
                  </el-col>
                  <el-col :span="2" class="text-center">-</el-col>
                  <el-col :span="11">
                    <el-form-item prop="latitude">
                      <el-input v-model.number="project.latitude" placeholder="纬度" />
                    </el-form-item>
                  </el-col>
                </el-form-item>
              </el-col>

              <el-col :xs="24" :sm="12">
                <el-form-item label="车道类型" prop="lane_type">
                  <el-select v-model="project.lane_type" placeholder="请选择车道类型">
                    <el-option
                      v-for="item in laneOptions"
                      :key="item.value"
                      :label="item.label"
                      :value="item.value"
                    />
                  </el-select>
                </el-form-item>
                <el-form-item label="设计速度" prop="design_speed">
                  <el-input v-model.number="project.design_speed">
                    <template #append>km/h</template>
                  </el-input>
                </el-form-item>
                <el-form-item label="大桥全长" prop="total_length">
                  <el-input v-model.number="project.total_length">
                    <template #append>米</template>
                  </el-input>
                </el-form-item>
                <el-form-item label="跨越龙江桥体长" prop="river_length">
                  <el-input v-model.number="project.river_length">
                    <template #append>米</template>
                  </el-input>
                </el-form-item>
              </el-col>

              <!-- 项目图片上传 -->
              <el-col :span="24">
                <el-form-item label="项目图片" prop="bridge_image" class="image-upload-item">
                  <el-upload
                    class="upload-demo"
                    :show-file-list="false"
                    :before-upload="beforeUpload"
                    :http-request="handleImageUpload"
                  >
                    <el-button type="primary">上传图片</el-button>
                    <template #tip>
                      <div class="el-upload__tip">只能上传 JPG/PNG 文件，且不超过 2MB</div>
                    </template>
                  </el-upload>
                  <div v-if="project.bridge_image" class="preview-container mt-10">
                    <img :src="getImageUrl(project.bridge_image)" :key="refreshImageKey" class="preview-image" />
                  </div>
                </el-form-item>
              </el-col>

              <el-col :span="24">
                <el-form-item label="项目地址" prop="address">
                  <el-input
                    v-model="project.address"
                    placeholder="详细地址"
                    type="textarea"
                    :rows="2"
                  />
                </el-form-item>
                <el-form-item label="项目简介" prop="description">
                  <el-input
                    v-model="project.description"
                    type="textarea"
                    :rows="4"
                    placeholder="项目详细描述"
                  />
                </el-form-item>
              </el-col>

              <el-col :span="24" class="form-actions">
                <el-button type="primary" @click="submitForm">保存更改</el-button>
                <el-button @click="resetForm">重置</el-button>
              </el-col>
            </el-row>
          </el-form>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed, onMounted } from 'vue';
import { ElMessage } from 'element-plus';
import { useRoute } from 'vue-router';
import dayjs from 'dayjs';
import * as api from './api';
import { getBaseURL } from '/@/utils/baseUrl';
import { successMessage } from '/@/utils/message';

const route = useRoute();
const projectFormRef = ref();
const refreshImageKey = ref(0); // 添加一个刷新图片的key

// 项目数据
const project = reactive({
  id: 1,
  name: '',
  status: 0,
  longitude: 0,
  latitude: 0,
  total_length: 0,
  river_length: 0, // 新增字段
  lane_type: 1,
  design_speed: 0,
  address: '',
  description: '',
  bridge_image: '', // 项目图片
  update_datetime: ''
});

// 选项配置
const statusOptions = [
  { value: 0, label: '筹备中' },
  { value: 1, label: '进行中' },
  { value: 2, label: '竣工' },
  { value: 3, label: '暂停中' }
];

const laneOptions = [
  { value: 1, label: '单向双车道' },
  { value: 2, label: '双向四车道' },
  { value: 3, label: '双向六车道' },
  { value: 4, label: '双向八车道' }
];

// 表单验证规则
const rules = reactive({
  name: [{ required: true, message: '请输入项目名称', trigger: 'blur' }],
  status: [{ required: true, message: '请选择项目状态', trigger: 'change' }],
  longitude: [
    { required: true, message: '请输入经度', trigger: 'blur' },
    { type: 'number', message: '必须为数字值' }
  ],
  latitude: [
    { required: true, message: '请输入纬度', trigger: 'blur' },
    { type: 'number', message: '必须为数字值' }
  ],
  total_length: [
    { required: true, message: '请输入大桥全长', trigger: 'blur' },
    { type: 'number', message: '必须为数字值' }
  ],
  river_length: [ // 新增字段的验证规则
    { required: true, message: '请输入跨越龙江桥体长', trigger: 'blur' },
    { type: 'number', message: '必须为数字值' }
  ],
  lane_type: [{ required: true, message: '请选择车道类型', trigger: 'change' }],
  design_speed: [
    { required: true, message: '请输入设计速度', trigger: 'blur' },
    { type: 'number', message: '必须为数字值' }
  ],
  address: [{ required: true, message: '请输入项目地址', trigger: 'blur' }]
});

// 计算属性
const formatUpdateTime = computed(() => {
  return project.update_datetime
    ? dayjs(project.update_datetime).format('YYYY-MM-DD HH:mm')
    : '暂无更新记录';
});

// 方法
const getStatusText = (status: number) => {
  return statusOptions.find(item => item.value === status)?.label || '未知状态';
};

const getLaneTypeText = (type: number) => {
  return laneOptions.find(item => item.value === type)?.label || '未知类型';
};

// 加载项目数据
const loadProjectData = async () => {
  try {
    const res = await api.GetProjectInfo();
    Object.assign(project, res.data);
  } catch (error) {
    ElMessage.error('获取项目信息失败');
  }
};

// 提交表单
const submitForm = async () => {
  try {
    await api.UpdateProjectInfo(project);
    ElMessage.success('项目信息更新成功');
  } catch (error) {
    ElMessage.error('项目信息更新失败');
  }
};

// 重置表单
const resetForm = () => {
  projectFormRef.value?.resetFields();
  loadProjectData();
};

// 图片上传处理
const handleImageUpload = async (options: any) => {
  const formData = new FormData();
  formData.append('file', options.file);
  try {
    // 上传图片
    const res = await api.uploadAvatar(formData, true);
    if (res.code === 2000) {
      const imageUrl = res.data.url;
      successMessage('图片上传成功');
      
      // 调用API更新项目信息
      try {
        const updateRes = await api.UpdateProjectInfo({
          ...project,
          bridge_image: imageUrl
        });
        
        if (updateRes.code === 2000) {
          successMessage('项目信息更新成功');
          
          // 强制刷新图片显示 - 关键处理
          const timestamp = Date.now();
          refreshImageKey.value = timestamp;
          
          // 创建一个新的Image对象预加载图片
          const newImage = new Image();
          const fullUrl = getImageUrl(imageUrl);
          
          // 图片加载完成后更新DOM
          newImage.onload = () => {
            setTimeout(() => {
              // 强制刷新当前显示的图片
              const displayImages = document.querySelectorAll('.project-image, .preview-image') as NodeListOf<HTMLImageElement>;
              displayImages.forEach(img => {
                if (img) img.src = fullUrl;
              });
              
              // 更新本地数据
              project.bridge_image = imageUrl;
              
              // 强制刷新整个页面
              setTimeout(() => {
                loadProjectData();
              }, 300);
            }, 0);
          };
          
          // 开始加载图片
          newImage.src = fullUrl;
        } else {
          ElMessage.error(`项目信息更新失败: ${updateRes.msg || '未知错误'}`);
        }
      } catch (error) {
        console.error('项目信息更新错误:', error);
        ElMessage.error('项目信息更新失败');
      }
    } else {
      ElMessage.error(`图片上传失败: ${res.msg || '未知错误'}`);
    }
  } catch (error) {
    console.error('图片上传错误:', error);
    ElMessage.error('图片上传失败');
  }
};

// 图片地址处理
const getImageUrl = (url: string) => {
  if (!url) return '';
  
  // 确保URL是最新的，添加时间戳防止缓存
  const timestamp = refreshImageKey.value || new Date().getTime();
  const baseUrl = url.startsWith('http') ? url : `${getBaseURL()}${url}`;
  
  // 检查URL是否已经有参数
  const hasParams = baseUrl.includes('?');
  const connector = hasParams ? '&' : '?';
  
  return `${baseUrl}${connector}t=${timestamp}`;
};


// 修改beforeUpload验证
const beforeUpload = (file: File) => {
  const isImage = file.type === 'image/jpeg' || file.type === 'image/png';
  if (!isImage) {
    ElMessage.error('只能上传 JPG/PNG 格式图片!');
    return false;
  }
  const isLt2M = file.size / 1024 / 1024 < 2;
  if (!isLt2M) {
    ElMessage.error('图片大小不能超过 2MB!');
    return false;
  }
  return true;
};

onMounted(() => {
  loadProjectData();
});
</script>

<style scoped lang="scss">
@import '/@/theme/mixins/index.scss';

.project {
  .project-information {
    display: flex;
    align-items: center;
    gap: 20px;

    &-left {
      width: 160px;
      height: 120px;
      border-radius: 6px;
      overflow: hidden;

      .project-image-display {
        width: 100%;
        height: 100%;
        display: flex;
        justify-content: center;
        align-items: center;
        background-color: #f5f5f5;

        .project-image {
          max-width: 100%;
          max-height: 100%;
          object-fit: contain;
        }
      }

      .project-image-placeholder {
        width: 100%;
        height: 100%;
        display: flex;
        justify-content: center;
        align-items: center;
        background-color: #f5f5f5;
        color: #999;
        font-size: 14px;
      }
    }

    &-right {
      flex: 1;
      .project-title {
        font-size: 20px;
        font-weight: 500;
        color: var(--el-text-color-primary);
      }

      .project-item {
        display: flex;
        align-items: center;
        font-size: 14px;
        margin-bottom: 8px;

        &-label {
          color: var(--el-text-color-secondary);
          min-width: 80px;
        }

        &-value {
          color: var(--el-text-color-primary);
        }
      }
    }
  }

  .project-stats {
    list-style: none;
    padding: 0;

    .project-stat-item {
      display: flex;
      justify-content: space-between;
      padding: 12px 0;
      border-bottom: 1px solid var(--el-border-color-light);

      .label {
        color: var(--el-text-color-secondary);
      }

      .value {
        font-weight: 500;
        color: var(--el-text-color-primary);
      }
    }
  }

  .project-form {
    :deep(.el-form-item__label) {
      font-weight: 500;
    }

    .form-actions {
      display: flex;
      justify-content: flex-end;
      padding-top: 20px;
      border-top: 1px solid var(--el-border-color-light);
      margin-top: 20px;
    }

    .preview-container {
      margin-top: 10px;
      .preview-image {
        max-width: 300px;
        max-height: 200px;
        border-radius: 4px;
        border: 1px solid var(--el-border-color-light);
      }
    }

    .image-upload-item {
      :deep(.el-upload) {
        display: inline-block;
      }
    }
  }
}
</style>