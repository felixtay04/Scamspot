<template>
  <div class="relative w-full h-screen overflow-auto">
    <img
      src="@/assets/picture/scam_detector_bg.png"
      alt="Hero"
      class="absolute inset-0 w-full h-full object-cover opacity-25"
    />

    <!-- Mobile view -->
    <div
      class="flex md:hidden relative mt-10 z-10 flex-col justify-center h-full items-center px-4"
    >
      <main
        class="flex-1 flex flex-col w-full max-w-lg"
        v-bind:class="{ 'opacity-30': showQRTutorialPage }"
      >
        <h1 class="text-3xl font-bold text-black mb-4 text-center">SCAM DETECTION MODEL</h1>

        <textarea
          v-model="inputText"
          @input="handleInput"
          @paste="handlePaste"
          class="placeholder:text-center mt-2 bg-gray-50 border border-gray-300 text-gray-900 text-sm rounded-3xl focus:ring-blue-500 focus:border-blue-500 block w-full p-2.5 min-h-[150px] max-h-[400px] resize-y overflow-auto"
          :placeholder="'Please insert SMS text or email content to check for scam'"
          :disabled="isAnalyzing"
          :maxlength="MAX_INPUT_LENGTH"
        ></textarea>

        <!-- Split Buttons -->
        <div class="flex mt-4 gap-2">
          <button
            @click="clearText"
            class="flex-1 bg-gray-500 hover:bg-gray-600 text-white font-bold py-2 px-4 rounded-3xl transition-colors"
          >
            Clear
          </button>
          <button
            @click="analyzeText"
            :disabled="isAnalyzing || !inputText.trim()"
            class="flex-1 bg-blue-600 hover:bg-blue-700 disabled:bg-gray-400 text-white font-bold py-2 px-4 rounded-3xl transition-colors"
          >
            {{ isAnalyzing ? 'Analyzing...' : 'Analyze for Scam' }}
          </button>
        </div>

        <!-- Results Section -->
        <div v-if="result" class="mt-6">
          <div
            :class="[
              'text-white p-4 rounded-3xl text-center',
              result.riskLevel === 'SAFE' ? 'bg-green-600' :
              result.riskLevel === 'CAUTION' ? 'bg-orange-400' : 'bg-red-600'
            ]"
          >
            <h3 class="font-bold text-lg mb-2">
              {{ result.riskLevel === 'SAFE' ? '✅ APPEARS LEGITIMATE' :
                result.riskLevel === 'CAUTION' ? '⚠️ BE CAREFUL!' :
                '🚨SCAM DETECTED' }}
            </h3>
            <p class="mb-2">
              {{ result.riskLevel === 'SAFE' ? 'This message appears safe. You can likely trust it.' :
                result.riskLevel === 'CAUTION' ? 'This message needs your attention. Double-check before clicking anything or sharing personal information.' :
                'This message is very suspicious! Do NOT click any links, download anything, or give out your personal information.' }}
            </p>
            <!-- <p class="text-sm mt-1">Detected as: {{ result.context }}</p> -->

            <!-- Top signals -->
            <div v-if="result && result.topWords && result.topWords.length" class="mt-4 text-left">
              <p class="text-sm font-semibold mb-2">Top signals:</p>
              <div class="flex flex-wrap gap-2 justify-center">
                <span
                  v-for="tw in result.topWords"
                  :key="tw.word + String(tw.contribution)"
                  class="px-2 py-1 rounded-2xl bg-white/20"
                  :title="`${tw.word}: ${typeof tw.contribution === 'number' ? tw.contribution.toFixed(3) : tw.contribution}`"
                >
                  {{ tw.word }}
                  <!-- <span v-if="typeof tw.contribution === 'number'" class="opacity-80">
                    ({{ tw.contribution.toFixed(2) }})
                  </span> -->
                </span>
              </div>
            </div>
          </div>
        </div>

        <!-- Error Message -->
        <div
          v-if="errorMessage"
          class="mt-4 bg-red-100 border border-red-400 text-red-700 px-4 py-3 rounded-3xl"
          v-html="sanitizeHtml(errorMessage)"
        ></div>

        <!-- Info -->
        <div class="mt-10">
          <div class="bg-blue-900 text-white p-2.5 rounded-3xl">
            Scam detection model is an AI powered tool designed to detect scam messages. By using
            this tool, it is expected users will decrease the probability to get scammed
          </div>
        </div>

        <!-- User Guide Section -->
        <div class="mt-6">
          <p class="text-black font-bold text-center" style="font-family: 'League Spartan'">
            Got scammed? Click below for next steps.
          </p>
          <div class="flex justify-center mt-3">
            <button
              @click="goToRecommendationGuide"
              class="bg-blue-900 hover:bg-blue-800 text-white font-bold py-2 px-6 rounded-3xl transition-colors"
              style="font-family: 'League Spartan'"
            >
              WHAT'S NEXT
            </button>
          </div>
        </div>

        <!-- QR Code Section -->
        <!-- <div class="mt-10 flex flex-col items-center text-center uppercase text-xs">
          <span class="mb-2 text-black font-medium max-w-24">
            Click this QR Code below to connect to your phone
          </span>
          <div @click="onQRCodeClick" class="bg-blue-900 p-2 rounded cursor-pointer hover:bg-blue-800 transition-colors">
            <img class="w-12 h-12" src="@/assets/picture/qr_code_home.svg" />
          </div>
        </div> -->
      </main>
    </div>

    <!-- Desktop/Tablet view -->
    <div class="hidden md:flex relative mt-10 z-10 flex-col justify-center h-full items-center">
      <main
        class="flex-1 flex flex-col w-full max-w-2xl lg:w-3/6"
        v-bind:class="{ 'opacity-30': showQRTutorialPage }"
      >
        <h1
          class="text-3xl md:text-4xl lg:text-5xl font-bold text-black mb-4 text-center"
          style="font-family: 'League Spartan'; font-size: clamp(28px, 5vw, 48px)"
        >
          SCAM DETECTION MODEL
        </h1>

        <textarea
          v-model="inputText"
          @input="handleInput"
          @paste="handlePaste"
          class="placeholder:text-center mt-2 bg-gray-50 border border-gray-300 text-gray-900 text-sm rounded-3xl focus:ring-blue-500 focus:border-blue-500 block w-full p-2.5 min-h-[150px] max-h-[400px] resize-y overflow-auto"
          :placeholder="'Please insert SMS text or email content to check for scam'"
          :disabled="isAnalyzing"
          :maxlength="MAX_INPUT_LENGTH"
        ></textarea>

        <!-- Split Buttons -->
        <div class="flex mt-4 gap-3">
          <button
            @click="clearText"
            class="flex-1 bg-gray-500 hover:bg-gray-600 text-white font-bold py-2 px-6 rounded-3xl transition-colors"
          >
            Clear
          </button>
          <button
            @click="analyzeText"
            :disabled="isAnalyzing || !inputText.trim()"
            class="flex-1 bg-blue-600 hover:bg-blue-700 disabled:bg-gray-400 text-white font-bold py-2 px-6 rounded-3xl transition-colors"
          >
            {{ isAnalyzing ? 'Analyzing...' : 'Analyze for Scam' }}
          </button>
        </div>

         <!-- Results Section -->
        <div v-if="result" class="mt-6">
          <div
            :class="[
              'text-white p-4 rounded-3xl text-center',
              result.riskLevel === 'SAFE' ? 'bg-green-600' :
              result.riskLevel === 'CAUTION' ? 'bg-orange-400' : 'bg-red-600'
            ]"
          >
            <h3 class="font-bold text-lg mb-2">
              {{ result.riskLevel === 'SAFE' ? '✅ APPEARS LEGITIMATE' :
                result.riskLevel === 'CAUTION' ? '⚠️ BE CAREFUL!' :
                '🚨SCAM DETECTED' }}
            </h3>
            <p class="mb-2">
              {{ result.riskLevel === 'SAFE' ? 'This message appears safe. You can likely trust it.' :
                result.riskLevel === 'CAUTION' ? 'This message needs your attention. Double-check before clicking anything or sharing personal information.' :
                'This message is very suspicious! Do NOT click any links, download anything, or give out your personal information.' }}
            </p>
            <!-- Top signals -->
            <div v-if="result && result.topWords && result.topWords.length" class="mt-4 text-left">
              <p class="text-sm font-semibold mb-2">Top signals:</p>
              <div class="flex flex-wrap gap-2 justify-center">
                <span
                  v-for="tw in result.topWords"
                  :key="tw.word + String(tw.contribution)"
                  class="px-2 py-1 rounded-2xl bg-white/20"
                  :title="`${tw.word}: ${typeof tw.contribution === 'number' ? tw.contribution.toFixed(3) : tw.contribution}`"
                >
                  {{ tw.word }}
                  <!-- <span v-if="typeof tw.contribution === 'number'" class="opacity-80">
                    ({{ tw.contribution.toFixed(2) }})
                  </span> -->
                </span>
              </div>
            </div>
          </div>
        </div>

        <!-- Error Message -->
        <div
          v-if="errorMessage"
          class="mt-4 bg-red-100 border border-red-400 text-red-700 px-4 py-3 rounded-3xl"
          v-html="sanitizeHtml(errorMessage)"
        ></div>

        <!-- Info -->
        <div class="mt-10">
          <div class="bg-blue-900 text-white p-2.5 rounded-3xl">
            The Scam Detection Model is an AI-powered tool designed to identify scam messages and
            reduce your risk of falling victim to fraud.
          </div>
        </div>

        <!-- User Guide Section -->
        <div class="mt-6">
          <p class="text-black font-bold text-center text-lg" style="font-family: 'League Spartan'">
            Got scammed? Click below for next steps.
          </p>
          <div class="flex justify-center mt-4">
            <button
              @click="goToRecommendationGuide"
              class="bg-blue-900 hover:bg-blue-800 text-white font-bold py-2 px-6 rounded-3xl transition-colors"
              style="font-family: 'League Spartan'"
            >
              WHAT'S NEXT
            </button>
          </div>
        </div>

        <!-- QR Code Section -->
        <div class="mt-10 flex flex-col items-center text-center uppercase text-sm">
          <span class="mb-2 text-black font-bold max-w-32" style="font-family: 'League Spartan'">
            Is the scan message on your phone?
          </span>
          <div
            @click="onQRCodeClick"
            class="bg-blue-900 p-2 rounded cursor-pointer hover:bg-blue-800 transition-colors"
          >
            <img class="w-16 h-16" src="@/assets/picture/qr_code_detector.svg" />
          </div>
        </div>
      </main>
    </div>

    <!-- QR Tutorial Modal -->
    <div
      class="absolute top-0 bg-blue-900 rounded-xl p-2 z-10 w-80 md:w-96 left-1/2 transform -translate-x-1/2 mt-4"
      v-show="showQRTutorialPage > 0"
    >
      <!-- QR code tutorial page 1 -->
      <div
        class="bg-white w-full h-full size-64 rounded-xl p-2 text-center"
        v-show="showQRTutorialPage === 1"
      >
        <div class="py-3">
          <span class="block">Open your camera application in your phone</span>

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
              @click="showQRTutorialPage = showQRTutorialPage + 1"
              class="mt-4 mx-2 bg-blue-600 hover:bg-blue-700 text-white font-bold py-2 px-4 rounded-3xl transition-colors"
            >
              Next
            </button>
          </div>
        </div>
      </div>

      <!-- QR code tutorial page 2 -->
      <div
        class="bg-white w-full h-full size-64 rounded-xl p-2 text-center"
        v-show="showQRTutorialPage === 2"
      >
        <div class="py-3">
          <span class="block">Scan the <strong>QR code</strong></span>

          <div class="flex flex-1">
            <img src="@/assets/picture/qr_tutorial_search.png" />
          </div>

          <div class="text-center">
            <button
              @click="showQRTutorialPage = showQRTutorialPage - 1"
              class="mt-4 mx-2 bg-blue-600 hover:bg-blue-700 text-white font-bold py-2 px-4 rounded-3xl transition-colors"
            >
              Back
            </button>
            <button
              @click="showQRTutorialPage = showQRTutorialPage + 1"
              class="mt-4 mx-2 bg-blue-600 hover:bg-blue-700 text-white font-bold py-2 px-4 rounded-3xl transition-colors"
            >
              Next
            </button>
          </div>
        </div>
      </div>

      <!-- QR code tutorial page 3 -->
      <div
        class="bg-white w-full h-full size-64 rounded-xl p-2 text-center"
        v-show="showQRTutorialPage === 3"
      >
        <div class="py-3">
          <span class="block">Then, it will directly open our website in your phone</span>

          <div class="flex flex-1">
            <img src="@/assets/picture/qr_tutorial_web_phone.png" />
          </div>

          <div class="text-center">
            <button
              @click="showQRTutorialPage = showQRTutorialPage - 1"
              class="mt-4 mx-2 bg-blue-600 hover:bg-blue-700 text-white font-bold py-2 px-4 rounded-3xl transition-colors"
            >
              Back
            </button>
            <button
              @click="showQRTutorialPage = showQRTutorialPage + 1"
              class="mt-4 mx-2 bg-blue-600 hover:bg-blue-700 text-white font-bold py-2 px-4 rounded-3xl transition-colors"
            >
              Next
            </button>
          </div>
        </div>
      </div>

      <!-- QR code tutorial page 4 -->
      <div
        class="bg-white w-full h-full size-64 rounded-xl p-2 text-center"
        v-show="showQRTutorialPage === 4"
      >
        <div class="py-3">
          <span class="block"
            >If you want to copy the scam message from your phone, click and hold the text box that
            has no text around it.</span
          >

          <div class="flex flex-1">
            <img src="@/assets/picture/qr_tutorial_phone_copy.png" />
          </div>

          <div class="text-center">
            <button
              @click="showQRTutorialPage = showQRTutorialPage - 1"
              class="mt-4 mx-2 bg-blue-600 hover:bg-blue-700 text-white font-bold py-2 px-4 rounded-3xl transition-colors"
            >
              Back
            </button>
            <button
              @click="showQRTutorialPage = showQRTutorialPage + 1"
              class="mt-4 mx-2 bg-blue-600 hover:bg-blue-700 text-white font-bold py-2 px-4 rounded-3xl transition-colors"
            >
              Next
            </button>
          </div>
        </div>
      </div>

      <!-- QR code tutorial page 5 -->
      <div
        class="bg-white w-full h-full size-64 rounded-xl p-2 text-center"
        v-show="showQRTutorialPage === 5"
      >
        <div class="py-3">
          <span class="block"
            >It will show the menu bar. After that, click the copy option from your phone. Then it
            will copy the text</span
          >

          <div class="flex flex-1">
            <img src="@/assets/picture/qr_tutorial_phone_menubar.png" />
          </div>

          <div class="text-center">
            <button
              @click="showQRTutorialPage = showQRTutorialPage - 1"
              class="mt-4 mx-2 bg-blue-600 hover:bg-blue-700 text-white font-bold py-2 px-4 rounded-3xl transition-colors"
            >
              Back
            </button>
            <button
              @click="showQRTutorialPage = showQRTutorialPage + 1"
              class="mt-4 mx-2 bg-blue-600 hover:bg-blue-700 text-white font-bold py-2 px-4 rounded-3xl transition-colors"
            >
              Next
            </button>
          </div>
        </div>
      </div>

      <!-- QR code tutorial page 6 -->
      <div
        class="bg-white w-full h-full size-64 rounded-xl p-2 text-center"
        v-show="showQRTutorialPage === 6"
      >
        <div class="py-3">
          <span class="block">Go back to our web page, and paste the text in the text box.</span>

          <div class="flex flex-1">
            <img src="@/assets/picture/qr_tutorial_web_paste.png" />
          </div>

          <div class="text-center">
            <button
              @click="showQRTutorialPage = showQRTutorialPage - 1"
              class="mt-4 mx-2 bg-blue-600 hover:bg-blue-700 text-white font-bold py-2 px-4 rounded-3xl transition-colors"
            >
              Back
            </button>
            <button
              @click="showQRTutorialPage = showQRTutorialPage + 1"
              class="mt-4 mx-2 bg-blue-600 hover:bg-blue-700 text-white font-bold py-2 px-4 rounded-3xl transition-colors"
            >
              Next
            </button>
          </div>
        </div>
      </div>

      <!-- QR code tutorial final page -->
      <div
        class="w-full h-full rounded-xl text-center"
        v-show="showQRTutorialPage === qrTutorialTotalPages"
      >
        <span class="block mt-2 text-white uppercase font-bold">Scan this QR Code</span>
        <span class="block text-white font-light">To connect to your phone</span>

        <div class="qr_code_container p-3 flex flex-1 flex-col items-center">
          <img class="max-h-72" src="@/assets/picture/qr_code_detector.svg" />
        </div>

        <button
          @click="showQRTutorialPage = 0"
          class="mb-4 bg-blue-600 hover:bg-blue-700 text-white font-bold py-2 px-4 rounded-3xl transition-colors"
        >
          Close
        </button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { nextTick } from 'vue'
const router = useRouter()

// Security configuration
const MAX_INPUT_LENGTH = 2000

const inputText = ref('')
const isAnalyzing = ref(false)
const result = ref(null)
const errorMessage = ref('')
const selectedType = ref('SMS')

// Track whether QR code tutorial is active; value of 0 indicates not shown
const qrTutorialTotalPages = 7
const showQRTutorialPage = ref(0)

// FastAPI URL Beanstalk
const API_BASE_URL = import.meta.env.VITE_API_DETECTOR_URL

// XSS Prevention - Input sanitization
const sanitizeInput = (text) => {
  if (typeof text !== 'string') return ''

  // Allow spaces, remove dangerous tags
  return text
    .replace(/<script\b[^<]*(?:(?!<\/script>)<[^<]*)*<\/script>/gi, '')
    .replace(/javascript:/gi, '')
    .replace(/on\w+\s*=/gi, '')
    .replace(/data:/gi, '')
    .replace(/\r?\n/g, '\n')
    .slice(0, MAX_INPUT_LENGTH)
}

// XSS Prevention - HTML sanitization for display
const sanitizeHtml = (html) => {
  if (typeof html !== 'string') return ''

  return html
    .replace(/<script\b[^<]*(?:(?!<\/script>)<[^<]*)*<\/script>/gi, '')
    .replace(/javascript:/gi, '')
    .replace(/on\w+\s*=/gi, '')
    .replace(/data:/gi, '')
    .replace(/<iframe\b[^<]*(?:(?!<\/iframe>)<[^<]*)*<\/iframe>/gi, '')
    .replace(/<object\b[^<]*(?:(?!<\/object>)<[^<]*)*<\/object>/gi, '')
    .replace(/<embed\b[^<]*(?:(?!<\/embed>)<[^<]*)*<\/embed>/gi, '')
    .replace(/<form\b[^<]*(?:(?!<\/form>)<[^<]*)*<\/form>/gi, '')
}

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
    const sanitizedText = sanitizeInput(inputText.value)

    if (!sanitizedText) {
      throw new Error('Invalid input')
    }

    const response = await fetch(`${API_BASE_URL}/predict`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'X-Requested-With': 'XMLHttpRequest',
      },
      body: JSON.stringify({ text: sanitizedText }),
    })

    if (!response.ok) {
      const msg = await response.text().catch(() => '')
      throw new Error(`HTTP ${response.status} ${msg}`)
    }

    const data = await response.json()

    if (!data || typeof data.label !== 'string' || typeof data.confidence !== 'number') {
      throw new Error('Invalid response format')
    }

    // Calculate risk level using 1 - confidence
    let riskScore
    if (data.label.toLowerCase() === 'scam') {
      riskScore = Math.max(0, Math.min(1, data.confidence))
    } else {
      riskScore = 1 - Math.max(0, Math.min(1, data.confidence))
    }

    let riskLevel
    if (riskScore >= 0 && riskScore < 0.35) {
      riskLevel = 'SAFE'
    } else if (riskScore >= 0.35 && riskScore < 0.6) {
      riskLevel = 'CAUTION'
    } else {
      riskLevel = 'DANGER'
    }

    result.value = {
      riskLevel,
      riskScore,
      confidence: Math.max(0, Math.min(1, data.confidence)),
      context: data.context || 'Unknown',
      topWords: Array.isArray(data.top_words) ? data.top_words : [],
    }

  } catch (error) {
    console.error('Analysis error:', error)
    errorMessage.value = 'Failed to analyze text. Check the API URL and that the Beanstalk service is up.'
  } finally {
    isAnalyzing.value = false
  }
}

function onQRCodeClick() {
  showQRTutorialPage.value = 1
}

function clearText() {
  inputText.value = ''
  clearResults()
}

function goToRecommendationGuide() {
  router.push('/recommendation-guide')
}

// Add this function to auto-resize textarea
const autoResize = (event) => {
  const textarea = event.target
  textarea.style.height = 'auto'
  textarea.style.height = textarea.scrollHeight + 'px'
}

// Update your handleInput and handlePaste functions
const handleInput = (event) => {
  const sanitized = sanitizeInput(event.target.value)
  inputText.value = sanitized
  clearResults()
  autoResize(event) // Add this line
}

const handlePaste = (event) => {
  event.preventDefault()
  const paste = (event.clipboardData || window.clipboardData).getData('text')
  const sanitized = sanitizeInput(paste)
  inputText.value = sanitized
  clearResults()

  // Trigger resize after paste
  nextTick(() => {
    autoResize({ target: event.target })
  })
}
</script>

<style>
.camera-icons {
  img {
    padding: 0 10px;
  }
}

/* Responsive utilities */
@media (max-width: 640px) {
  .text-3xl {
    font-size: 1.875rem;
  }
}

@media (min-width: 768px) and (max-width: 1024px) {
  .text-4xl {
    font-size: 2.25rem;
  }
}
</style>
