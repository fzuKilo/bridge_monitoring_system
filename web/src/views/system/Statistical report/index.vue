<template>
  <fs-page>
    <el-card :body-style="{ height: '100%' }">
      <fs-crud ref="crudRef" v-bind="crudBinding">
        <template #actionbar-right>
          <el-button type="success" size="default" @click="handleImport">
            导入
          </el-button>
        </template>
      </fs-crud>
    </el-card>
    
    <!-- 导入对话框 -->
    <el-dialog v-model="importDialogVisible" title="导入数据" width="400px">
      <div v-loading="loading">
        <el-upload
          ref="uploadRef"
          :limit="1"
          accept=".xlsx, .xls"
          :headers="uploadHeaders"
          :action="uploadUrl"
          :auto-upload="false"
          drag
          :on-progress="handleFileUploadProgress"
          :on-success="handleFileSuccess"
        >
          <i class="el-icon-upload"/>
          <div class="el-upload__text">
            将文件拖到此处，或
            <em>点击上传</em>
          </div>
          <template #tip>
            <div class="el-upload__tip" style="color:red">提示：仅允许导入"xls"或"xlsx"格式文件！</div>
          </template>
        </el-upload>
        <div>
          <el-button type="warning" style="font-size:14px;margin-top: 20px" @click="downloadTemplate">下载导入模板</el-button>
        </div>
      </div>
      <template #footer>
        <div class="dialog-footer">
          <el-button type="primary" :disabled="loading" @click="submitUpload">确 定</el-button>
          <el-button :disabled="loading" @click="importDialogVisible = false">取 消</el-button>
        </div>
      </template>
    </el-dialog>
  </fs-page>
</template>

<script lang="ts" setup name="statisticalreport">
import { useExpose, useCrud, useFs } from '@fast-crud/fast-crud';
import { createCrudOptions } from './crud';
import * as api from './api';
import { ref, onMounted } from 'vue';
import { auth } from '/@/utils/authFunction';
import { Session } from '/@/utils/storage';
import { getBaseURL } from '/@/utils/baseUrl';
import { request, downloadFile } from '/@/utils/service';
import { ElMessageBox } from 'element-plus';
import type { UploadInstance } from 'element-plus';

// 导入对话框相关
const importDialogVisible = ref(false);
const loading = ref(false);
const uploadRef = ref<UploadInstance>();
const uploadUrl = getBaseURL() + 'api/system/file/';
const uploadHeaders = { Authorization: 'JWT ' + Session.get('token') };

// 使用普通的createCrudOptions
const { crudBinding, crudRef, crudExpose } = useFs({
  createCrudOptions
});

// 打开导入对话框
const handleImport = () => {
  importDialogVisible.value = true;
};

// 下载导入模板
const downloadTemplate = () => {
  downloadFile({
    url: '/api/system/Statisticalreport/import_data/',
    params: {},
    method: 'get'
  });
};

// 文件上传中处理
const handleFileUploadProgress = () => {
  loading.value = true;
};

// 文件上传成功处理
const handleFileSuccess = (response: any) => {
  loading.value = true;
  
  // 发送导入请求
  request({
    url: '/api/system/Statisticalreport/import_data/',
    method: 'post',
    data: {
      url: response.data.url
    }
  }).then((response: any) => {
    loading.value = false;
    importDialogVisible.value = false;
    
    // 显示结果
    ElMessageBox.alert(
      `成功导入${response.data?.success || 0}条数据`,
      '导入完成',
      {
        confirmButtonText: '确定',
        type: 'success',
        callback: () => {
          // 刷新数据
          crudExpose.doRefresh();
        }
      }
    );
  }).catch((error: any) => {
    loading.value = false;
    importDialogVisible.value = false;
    
    // 检查是否有部分成功的数据
    if (error && error.data) {
      const successCount = error.data.success || 0;
      const errorCount = error.data.errors?.length || 0;
      const skippedCount = error.data.skipped?.length || 0;
      const warningCount = error.data.warnings?.length || 0;
      
      if (successCount > 0) {
        // 部分成功的情况
        let message = `导入结果：成功${successCount}条，`;
        if (errorCount > 0) message += `失败${errorCount}条，`;
        if (skippedCount > 0) message += `跳过${skippedCount}条，`;
        if (warningCount > 0) message += `有警告${warningCount}条，`;
        message = message.substring(0, message.length - 1); // 移除最后一个逗号
        
        ElMessageBox.alert(message, '导入部分成功', {
          confirmButtonText: '确定',
          type: 'warning',
          callback: () => {
            // 刷新数据
            crudExpose.doRefresh();
          }
        });
      } else {
        // 完全失败的情况
        ElMessageBox.alert(error.msg || '导入失败，请检查数据格式或联系管理员', '导入失败', {
          confirmButtonText: '确定',
          type: 'error'
        });
      }
    } else {
      // 其他错误情况
      ElMessageBox.alert('导入失败，请检查数据格式或联系管理员', '导入失败', {
        confirmButtonText: '确定',
        type: 'error'
      });
    }
  });
};

// 提交上传
const submitUpload = () => {
  uploadRef.value?.submit();
};

// 页面打开后获取列表数据
onMounted(() => {
  crudExpose.doRefresh();
});
</script>

<style lang="scss" scoped>
.el-card {
  height: 100%;
}

:deep(.el-tag) {
  margin-right: 5px;
}
</style>