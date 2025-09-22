<template>
  <div v-if="result" class="mt-6">
    <div
      :class="[
        'text-white p-4 rounded-3xl text-center',
        result.riskLevel === 'SAFE' ? 'bg-green-600' :
        result.riskLevel === 'CAUTION' ? 'bg-orange-400' : 'bg-red-600'
      ]"
    >
      <h3 class="font-bold text-lg mb-2">
        {{ getRiskTitle(result.riskLevel) }}
      </h3>
      <p class="mb-2">
        {{ getRiskMessage(result.riskLevel) }}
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
          </span>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
const props = defineProps({
  result: {
    type: Object,
    default: null
  }
})

const getRiskTitle = (riskLevel) => {
  switch (riskLevel) {
    case 'SAFE': return '✅ APPEARS LEGITIMATE'
    case 'CAUTION': return '⚠️ BE CAREFUL!'
    default: return '🚨SCAM DETECTED'
  }
}

const getRiskMessage = (riskLevel) => {
  switch (riskLevel) {
    case 'SAFE':
      return 'This message appears safe. You can likely trust it.'
    case 'CAUTION':
      return 'This message needs your attention. Double-check before clicking anything or sharing personal information.'
    default:
      return 'This message is very suspicious! Do NOT click any links, download anything, or give out your personal information.'
  }
}
</script>
