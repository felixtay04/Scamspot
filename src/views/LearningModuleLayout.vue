<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import LearningModule from '@/components/LearningModule.vue'
import Button from '@/components/UI/Button.vue'

const router = useRouter()
const route = useRoute()

function startLearning() {
  router.push('/learning-module/introduction-to-scams')
}

// Track fold/unfold of "Understanding Scam Types"
const openScamTypes = ref(false)

// Track mobile & window dropdown open/close
const mobileMenuOpen = ref(false)
const windowWidth = ref(window.innerWidth)

function handleResize() {
  windowWidth.value = window.innerWidth
}

onMounted(() => {
  window.addEventListener('resize', handleResize)
})
onUnmounted(() => {
  window.removeEventListener('resize', handleResize)
})

// Top-level modules with routes
const modules = [
  { name: 'Introduction To Scams', route: 'introduction-to-scams' },
  { name: 'Why People Fall Prey', route: 'why-people-fall-prey' },
  { name: 'Understanding Scam Types', route: null, hasSubmodules: true },
]

// Sub-items for "Understanding Scam Types"
const scamTypeSubs = [
  { name: 'Phishing Scams', route: 'phishing-scams' },
  { name: 'Impersonation Scams', route: 'impersonation-scams' },
  { name: 'Romance Scams', route: 'romance-scams' },
  { name: 'Investment Scams', route: 'investment-scams' },
  { name: 'Job Scams', route: 'job-scams' },
  { name: 'E-commerce Scams', route: 'ecommerce-scams' },
]

function toggleScamTypes() {
  openScamTypes.value = !openScamTypes.value
}

function toggleMobileMenu() {
  mobileMenuOpen.value = !mobileMenuOpen.value
}

// Navigation functions
function navigateToModule(route) {
  if (route) {
    router.push(`/learning-module/${route}`)
  }
}

function navigateToSubModule(route) {
  router.push(`/learning-module/${route}`)
  mobileMenuOpen.value = false
}

// First-time helper text
// const showHelper = ref(true)
// onMounted(() => {
//   // auto-hide after 8 seconds
//   const timer = setTimeout(() => {
//     showHelper.value = false
//   }, 8000)
//   onUnmounted(() => clearTimeout(timer))
// })
</script>

<template>
  <div class="flex">
    <!-- Desktop Sidebar -->
    <aside
      v-if="windowWidth >= 1024"
      class="w-64 bg-blue-900 text-white flex-col fixed top-[72px] left-0 h-[calc(100vh-72px)] overflow-y-auto"
    >
      <!-- Helper text (first-time only) -->
      <!-- <p
        v-if="showHelper"
        class="text-sm text-gray-200 p-3 bg-blue-800 rounded mb-2"
      >
        Click any module below to start learning!
      </p> -->

      <ul class="p-0">
        <li v-for="item in modules" :key="item.name" class="list-none">
          <!-- Foldable item -->
          <template v-if="item.hasSubmodules">
            <div
              class="flex items-center justify-between p-3 hover:bg-blue-800 cursor-pointer"
              @click="toggleScamTypes"
            >
              <span>{{ item.name }}</span>
              <span>{{ openScamTypes ? '▲' : '▼' }}</span>
            </div>

            <ul v-if="openScamTypes" class="pl-4">
              <li
                v-for="sub in scamTypeSubs"
                :key="sub.name"
                class="p-2 hover:bg-blue-700 cursor-pointer list-none text-base"
                @click="navigateToSubModule(sub.route)"
              >
                {{ sub.name }}
              </li>
            </ul>
          </template>

          <!-- Normal items -->
          <template v-else>
            <div class="p-3 hover:bg-blue-800 cursor-pointer" @click="navigateToModule(item.route)">
              {{ item.name }}
            </div>
          </template>
        </li>
      </ul>
    </aside>

    <!-- Mobile Dropdown Menu -->
    <div v-else class="w-full bg-blue-900 text-white fixed top-[72px] left-0 z-50">

      <button
        @click="toggleMobileMenu"
        class="w-full flex justify-between items-center px-4 py-3 bg-blue-800 focus:outline-none"
      >
        <span>Learning Modules</span>
        <span>{{ mobileMenuOpen ? '▲' : '▼' }}</span>
      </button>

      <ul v-if="mobileMenuOpen" class="p-0">
        <li v-for="item in modules" :key="item.name" class="list-none">
          <!-- Foldable item -->
          <template v-if="item.hasSubmodules">
            <div
              class="flex items-center justify-between px-4 py-2 hover:bg-blue-700 cursor-pointer"
              @click="toggleScamTypes"
            >
              <span>{{ item.name }}</span>
              <span>{{ openScamTypes ? '▲' : '▼' }}</span>
            </div>

            <ul v-if="openScamTypes" class="pl-6">
              <li
                v-for="sub in scamTypeSubs"
                :key="sub.name"
                class="px-4 py-2 hover:bg-blue-600 cursor-pointer list-none text-base"
                @click="navigateToSubModule(sub.route)"
              >
                {{ sub.name }}
              </li>
            </ul>
          </template>

          <!-- Normal items -->
          <template v-else>
            <div
              class="px-4 py-2 hover:bg-blue-700 cursor-pointer"
              @click="navigateToModule(item.route)"
            >
              {{ item.name }}
            </div>
          </template>
        </li>
      </ul>
    </div>

    <!-- Main content -->
    <main class="flex-1 p-6" :class="windowWidth >= 1024 ? 'lg:ml-64 pt-6' : 'pt-[120px]'">
      <LearningModule v-if="route.params.moduleName" :moduleName="route.params.moduleName" />
      <div v-else class="text-center py-12">
        <img
          src="@/assets/picture/module.png"
          alt="Get to Know Scam"
          class="w-98 h-98 mb-6 mt-12 object-contain"
        />
        <h1 class="text-3xl font-bold text-black mb-4 text-center">GET TO KNOW SCAM</h1>
        <Button :text="'GET STARTED'" :onClick="startLearning" />
      </div>
    </main>
  </div>
</template>

<style scoped>
/* Optional: add subtle pulse animation for helper text */
@keyframes pulse {
  0%, 100% { transform: scale(1); }
  50% { transform: scale(1.05); }
}

.text-gray-200 {
  animation: pulse 1.5s ease-in-out infinite;
}
</style>
