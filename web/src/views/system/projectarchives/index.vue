<template>
  <fs-page>
    <el-card class="archives-card">
      <template #header>
        <div class="card-header">
          <div class="header-left">
            <span class="title">项目档案库</span>
          </div>
        </div>
      </template>
      
      <fs-crud ref="crudRef" v-bind="crudBinding">
        <!-- 文档标题列 -->
        <template #cell_document_title="scope">
          <el-tooltip
            :content="scope.row.document_title"
            placement="top"
            :show-after="300"
            effect="dark"
          >
            <div class="file-title-container">
              <el-button 
                type="primary" 
                link
                @click="handleDownload(scope.row)"
              >
                <span class="file-title-text">{{ getTruncatedTitle(scope.row.document_title) }}</span>
              </el-button>
            </div>
          </el-tooltip>
        </template>

        <!-- 文件链接列 -->
        <template #cell_file_url="scope">
          <el-tooltip
            :content="scope.row.file_url"
            placement="top"
            :show-after="300"
            effect="dark"
            max-width="400px"
          >
            <div class="file-link-container">
              <el-button
                type="primary"
                link
                size="small"
                @click="openFile(scope.row)"
              >
                <span class="file-link-text">{{ getShortFileName(scope.row.file_url) }}</span>
              </el-button>
            </div>
          </el-tooltip>
        </template>
      </fs-crud>
    </el-card>
  </fs-page>
</template>

<script lang="ts" setup name="projectArchive">
import { ref, onMounted } from 'vue';
import { useExpose, useCrud } from '@fast-crud/fast-crud';
import { createCrudOptions } from './crud';
import * as api from './api';
import { getBaseURL } from '/@/utils/baseUrl';
import { ElMessage } from 'element-plus';

const apiPrefix = '/api/system/ProjectArchives/';

// crud组件引用
const crudRef = ref();
const crudBinding = ref();
const { crudExpose } = useExpose({ crudRef, crudBinding });

// 文件下载处理
const handleDownload = (row: any): void => {
  if (!row.file_url) {
    ElMessage.warning('该文件无法下载，请联系管理员');
    return;
  }
  window.open(getBaseURL(row.file_url), '_blank');
};

// 打开文件
const openFile = (row: any): void => {
  if (!row.file_url) {
    ElMessage.warning('该文件链接不可用');
    return;
  }
  window.open(getBaseURL(row.file_url), '_blank');
};

// 截断文档标题
const getTruncatedTitle = (title: string): string => {
  if (!title) return '';
  
  const maxLength = 15;
  if (title.length <= maxLength) return title;
  
  return title.substring(0, maxLength) + '...';
};

// 获取短文件名
const getShortFileName = (url: string): string => {
  if (!url) return '';
  
  // 获取文件名部分
  const parts = url.split('/');
  const fileName = parts[parts.length - 1];
  
  // 如果文件名已经很短，直接返回
  const maxLength = 15; // 缩短最大长度以使显示更精简
  if (fileName.length <= maxLength) return fileName;
  
  // 否则截断文件名
  const ext = fileName.lastIndexOf('.') > 0 ? fileName.substring(fileName.lastIndexOf('.')) : '';
  const name = fileName.substring(0, fileName.lastIndexOf('.') > 0 ? fileName.lastIndexOf('.') : fileName.length);
  
  if (ext) {
    // 保留扩展名，截断文件名部分
    const truncatedName = name.substring(0, maxLength - ext.length - 3) + '...';
    return truncatedName + ext;
  } else {
    // 没有扩展名，直接截断
    return name.substring(0, maxLength - 3) + '...';
  }
};

// 初始化CRUD配置
const { crudOptions } = createCrudOptions({ crudExpose });
useCrud({ crudExpose, crudOptions });

// 页面加载时刷新数据
onMounted(() => {
  crudExpose.doRefresh();
});
</script>

<style lang="scss">
.archives-card {
  margin: 0;
  height: calc(100vh - 150px);
  min-height: 500px;

  .el-card__body {
    height: calc(100% - 60px);
    padding: 0;
    overflow: auto;
  }
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  
  .header-left {
    .title {
      font-size: 16px;
      font-weight: bold;
    }
  }
}

/* 文件链接样式优化 */
.file-link-container {
  max-width: 180px;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  display: inline-block;
  
  .file-link-text {
    display: inline-block;
    max-width: 100%;
    vertical-align: middle;
  }
}

/* 文档标题样式优化 */
.file-title-container {
  max-width: 150px;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  display: inline-block;
  
  .file-title-text {
    display: inline-block;
    max-width: 100%;
    vertical-align: middle;
  }
}

/* 表格样式优化 */
.el-table {
  .cell {
    line-height: 20px;
  }
  
  th {
    background-color: #f6f8fa;
    font-weight: 600;
  }
  
  .el-table__row {
    td {
      padding: 8px 0;
    }
  }
}

/* 保密文件行样式 */
.confidential-row {
  background-color: rgba(245, 108, 108, 0.1);
  
  &:hover > td {
    background-color: rgba(245, 108, 108, 0.2) !important;
  }
}
</style>