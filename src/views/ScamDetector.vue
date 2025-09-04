<template>
  <div class="relative w-full h-screen overflow-hidden">
    <img
      src="@/assets/picture/scam_detector_bg.png"
      alt="Hero"
      class="absolute inset-0 w-full h-full object-cover opacity-25"
    />

    <!-- Desktop/Tablet view -->
    <div class="hidden md:flex relative mt-10 z-10 flex-col justify-center h-full items-center">
      <main class="flex-1 flex flex-col w-3/6" v-bind:class="{ 'opacity-30': showQRTutorialPage }">
        <h1 class="text-5xl font-bold text-black mb-4 text-center">SCAM DETECTION MODEL</h1>

        <textarea
          v-model="inputText"
          @input="clearResults"
          class="placeholder:text-center mt-5 bg-gray-50 border border-gray-300 text-gray-900 text-sm rounded-3xl focus:ring-blue-500 focus:border-blue-500 block w-full p-2.5 min-h-[100px]"
          placeholder="Please insert text to check for scam"
          :disabled="isAnalyzing"
        ></textarea>

        <button
          @click="analyzeText"
          :disabled="isAnalyzing || !inputText.trim()"
          class="mt-4 bg-blue-600 hover:bg-blue-700 disabled:bg-gray-400 text-white font-bold py-2 px-4 rounded-3xl transition-colors"
        >
          {{ isAnalyzing ? 'Analyzing...' : 'Analyze for Scam' }}
        </button>

        <!-- Results Section -->
        <div v-if="result" class="mt-6">
          <div :class="['text-white p-4 rounded-3xl text-center', result.colorClass]">
            <!-- Show status in header -->
            <h3 class="font-bold text-lg mb-2">Result: {{ result.status.toUpperCase() }}</h3>
            <p class="mb-2">{{ result.alertText }}</p>
            <p class="text-sm">Confidence: {{ Math.round(result.confidence * 100) }}%</p>

            <div v-if="result.topWords.length > 0" class="mt-2 text-sm">
              <strong>Top contributing words to the result:</strong>
              <span v-for="(word, idx) in result.topWords" :key="idx" class="ml-1"> {{ word }} 
                {{ word }}<span v-if="idx < result.topWords.length - 1">,</span>
              </span>
            </div>
          </div>
        </div>

        <!-- Error Message -->
        <div
          v-if="errorMessage"
          class="mt-4 bg-red-100 border border-red-400 text-red-700 px-4 py-3 rounded-3xl"
        >
          {{ errorMessage }}
        </div>

        <div class="mt-10">
          <div class="bg-blue-900 text-white p-2.5 rounded-3xl">
            Scam detection model is a AI powered tool designed to detect scam messages. By using
            this tool, it is expected users will decrease the probability to get scammed
          </div>
        </div>

        <!-- QR Code -->
        <div
          class="absolute flex flex-1 flex-col items-center text-center uppercase right-16 bottom-48 size-48"
        >
          Click this QR Code below to connect to your phone
          <div @click="onQRCodeClick" class="bg-blue-900 p-2">
            <img class="small-img" src="@/assets/picture/qr_code_home.svg" />
          </div>
        </div>
      </main>

      <div
        class="absolute top-0 bg-blue-900 rounded-xl p-2 z-10 size-96"
        v-show="showQRTutorialPage > 0"
      >
        <!-- QR code tutorial page 1 -->
        <div
          class="bg-white w-full h-full size-64 rounded-xl p-2 text-center"
          v-show="showQRTutorialPage === 1"
        >
          <span class="block mt-10">Open your camera application in your phone</span>

          <div class="camera-icons flex flex-1 mt-10">
            <img class="small-img" src="@/assets/picture/camera_icon_1.png" />
            <img class="small-img" src="@/assets/picture/camera_icon_2.png" />
            <img class="small-img" src="@/assets/picture/camera_icon_3.png" />
          </div>

          <span class="block mt-10">Usually it looks like icons above</span>

          <div class="text-center">
            <button
              @click="showQRTutorialPage = qrTutorialTotalPages"
              class="mt-4 mx-2 bg-blue-600 hover:bg-blue-700 text-white font-bold py-2 px-4 rounded-3xl transition-colors"
            >
              Skip
            </button>
            <button
              class="mt-4 mx-2 bg-blue-600 hover:bg-blue-700 text-white font-bold py-2 px-4 rounded-3xl transition-colors"
            >
              Next
            </button>
          </div>
        </div>

        <!-- QR code tutorial final page (ie. show QR code to scan) -->
        <div
          class="w-full h-full rounded-xl text-center"
          v-show="showQRTutorialPage === qrTutorialTotalPages"
        >
          <span class="block mt-2 text-white uppercase font-bold">Scan this QR Code</span>
          <span class="block text-white font-light">To connect to your phone</span>

          <div class="qr_code_container p-3 flex flex-1 flex-col items-center">
            <img class="max-h-72" src="@/assets/picture/qr_code_home.svg" />
          </div>

          <!--          <div class="text-center">-->
          <!--            <button-->
          <!--              class="mt-4 mx-2 bg-blue-600 hover:bg-blue-700 text-white font-bold py-2 px-4 rounded-3xl transition-colors"-->
          <!--            >-->
          <!--              Skip-->
          <!--            </button>-->
          <!--            <button-->
          <!--              class="mt-4 mx-2 bg-blue-600 hover:bg-blue-700 text-white font-bold py-2 px-4 rounded-3xl transition-colors"-->
          <!--            >-->
          <!--              Next-->
          <!--            </button>-->
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'

const inputText = ref('')
const isAnalyzing = ref(false)
const result = ref(null)
const errorMessage = ref('')

// Track whether QR code tutorial is active; value of 0 indicates not shown
const qrTutorialTotalPages = 5
const showQRTutorialPage = ref(0)

// FastAPI URL Beanstalk
const API_BASE_URL = import.meta.env.VITE_API_DETECTOR_URL || 'http://localhost:3000'

const clearResults = () => {
  result.value = null
  errorMessage.value = ''
}

const analyzeText = async () => {
  if (!inputText.value.trim() || isAnalyzing.value) return

  isAnalyzing.value = true
  errorMessage.value = ''
  result.value = null

  try {
    const response = await fetch(`${API_BASE_URL}/predict`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ text: inputText.value }),
    })

    if (!response.ok) {
      const msg = await response.text().catch(() => '')
      throw new Error(`HTTP ${response.status} ${msg}`)
    }

    const data = await response.json()
    // data = { prediction: 0|1|2, probability, top_words }

    let status = 'legitimate'
    let alertText = '✅ Appears legitimate based on the model.'
    let colorClass = 'bg-green-600'

    if (data.prediction === 1) {
      status = 'spam'
      alertText = '⚠️ This looks like a spam message based on the model.'
      colorClass = 'bg-yellow-600'
    } else if (data.prediction === 2) {
      status = 'scam'
      alertText = '🚨 This looks like a scam message based on the model.'
      colorClass = 'bg-red-600'
    }

    result.value = {
      status,
      alertText,
      colorClass,
      confidence: data.probability,
      topWords: data.top_words || [],
    }
  } catch (error) {
    console.error('Analysis error:', error)
    errorMessage.value =
      'Failed to analyze text. Check the API URL and that the Beanstalk service is up.'
  } finally {
    isAnalyzing.value = false
  }
}

// handler for clicking QR code
function onQRCodeClick() {
  showQRTutorialPage.value = 1
}
</script>

<style>
.camera-icons {
  img {
    padding: 0 10px;
  }
}
</style>