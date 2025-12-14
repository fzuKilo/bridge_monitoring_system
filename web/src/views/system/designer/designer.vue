<template>
    <div id="designer">
      <go-view-designer></go-view-designer>
    </div>
  </template>
  
  <script>
  import { GoViewDesigner } from 'go-view';
  
  export default {
    components: {
      GoViewDesigner
    }
  };
  </script>
  
  <style scoped>
  #designer {
    width: 100%;
    height: 100vh;
  }
  </style>