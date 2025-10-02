<template>
  <div class="scam-dashboard" id="app">
    <header class="header">
      <h1>Scam Statistics</h1>
      <p>Monitor and analyze scam reports across Australia</p>
    </header>

    <div v-if="loading" class="loading">Loading data...</div>
    <div v-if="error" class="error">{{ error }}</div>

    <div v-if="!loading && !error">

      <section class="summary-section">
        <h2 class="section-title">💰 Top Scam Losses</h2>
        <div class="summary-grid">
          <div
            v-for="scam in scamLoss"
            :key="scam.Scam_Type"
            class="summary-card"
          >
            <h3>{{ scam.Scam_Type }}</h3>
            <div class="value">${{ formatCurrency(scam.Total_Lost) }}</div>
            <div class="label">Total Amount Lost</div>
          </div>
        </div>
      </section>

      <!-- Contact Mode Summary -->
      <section class="summary-section">
        <h2 class="section-title">📱 Contact Methods</h2>
        <div class="summary-grid">
          <div
            v-for="contact in contactMode"
            :key="contact.Contact_Mode"
            class="summary-card"
          >
            <h3>{{ contact.Contact_Mode }}</h3>
            <div class="value">{{ formatNumber(contact.Reports) }}</div>
            <div class="label">Total Reports</div>
          </div>
        </div>
      </section>

      <!-- Charts via iframe -->
      <section class="charts-section">
        <div class="chart-container">
          <h3 class="chart-title">📈 Scams Trend Over Time</h3>
          <iframe
            :src="`${apiBaseUrl}/charts/line?state=${selectedState}`"
            style="width:100%; height:400px; border:none;"
          ></iframe>
        </div>

        <div class="chart-container">
          <h3 class="chart-title">🥧 Scam Distribution</h3>
          <iframe
            :src="`${apiBaseUrl}/charts/pie?state=${selectedState}`"
            style="width:100%; height:400px; border:none;"
          ></iframe>
        </div>

        <div class="chart-container">
          <h3 class="chart-title">📊 Scam Comparison</h3>
          <iframe
            :src="`${apiBaseUrl}/charts/bar?state=${selectedState}`"
            style="width:100%; height:400px; border:none;"
          ></iframe>
        </div>
      </section>
    </div>
  </div>
</template>

<script>
export default {
  name: "App",
  data() {
    return {
      selectedState: "ALL",
      scamLoss: [],
      contactMode: [],
      loading: true,
      error: null,
      apiBaseUrl: "http://127.0.0.1:8000",
    };
  },
  mounted() {
    this.fetchData();
  },
  methods: {
    async fetchData() {
      this.loading = true;
      this.error = null;

      try {
        const [scamLossRes, contactModeRes] = await Promise.all([
          fetch(`${this.apiBaseUrl}/summary/scam_loss?state=${this.selectedState}`),
          fetch(`${this.apiBaseUrl}/summary/contact_mode?state=${this.selectedState}`),
        ]);

        if (!scamLossRes.ok) throw new Error("Failed to fetch scam loss data");
        if (!contactModeRes.ok) throw new Error("Failed to fetch contact mode data");

        this.scamLoss = await scamLossRes.json();
        this.contactMode = await contactModeRes.json();
      } catch (err) {
        this.error = err.message;
      } finally {
        this.loading = false;
      }
    },
    formatCurrency(value) {
      return new Intl.NumberFormat("en-AU", { minimumFractionDigits: 0 }).format(value);
    },
    formatNumber(value) {
      return new Intl.NumberFormat("en-AU").format(value);
    },
  },
};
</script>

<style scoped>
.scam-dashboard {
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, sans-serif;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  min-height: 100vh;
  margin: 0;
}

* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

#app {
  max-width: 1400px;
  margin: 0 auto;
  padding: 20px;
}

.header {
  text-align: center;
  color: white;
  margin-bottom: 30px;
}

.header h1 {
  font-size: 2.5rem;
  margin-bottom: 10px;
  text-shadow: 2px 2px 4px rgba(0,0,0,0.2);
}

.state-selector {
  background: rgba(255, 255, 255, 0.95);
  padding: 20px;
  border-radius: 12px;
  margin-bottom: 30px;
  box-shadow: 0 8px 16px rgba(0,0,0,0.1);
}

.state-selector label {
  font-weight: 600;
  color: #667eea;
  margin-right: 15px;
  font-size: 1.1rem;
}

.state-selector select {
  padding: 10px 20px;
  border: 2px solid #667eea;
  border-radius: 8px;
  font-size: 1rem;
  cursor: pointer;
  background: white;
  color: #333;
  transition: all 0.3s ease;
}

.state-selector select:hover {
  border-color: #764ba2;
}

.summary-section {
  margin-bottom: 30px;
}

.section-title {
  color: white;
  font-size: 1.5rem;
  margin-bottom: 15px;
  font-weight: 600;
}

.summary-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
  gap: 20px;
  margin-bottom: 40px;
}

.summary-card {
  background: rgba(255, 255, 255, 0.95);
  padding: 25px;
  border-radius: 12px;
  box-shadow: 0 8px 16px rgba(0,0,0,0.1);
  transition: transform 0.3s ease, box-shadow 0.3s ease;
}

.summary-card:hover {
  transform: translateY(-5px);
  box-shadow: 0 12px 24px rgba(0,0,0,0.15);
}

.summary-card h3 {
  color: #667eea;
  font-size: 0.9rem;
  text-transform: uppercase;
  letter-spacing: 1px;
  margin-bottom: 8px;
}

.summary-card .value {
  color: #333;
  font-size: 1.8rem;
  font-weight: 700;
  margin-bottom: 5px;
}

.summary-card .label {
  color: #666;
  font-size: 0.95rem;
}

.charts-section {
  display: grid;
  grid-template-columns: 1fr;
  gap: 30px;
}

.chart-container {
  background: rgba(255, 255, 255, 0.95);
  padding: 25px;
  border-radius: 12px;
  box-shadow: 0 8px 16px rgba(0,0,0,0.1);
  min-height: 500px;
}

.chart-title {
  color: #667eea;
  font-size: 1.3rem;
  margin-bottom: 20px;
  font-weight: 600;
  text-align: center;
}

.chart {
  width: 100%;
  height: 400px;
}

.loading {
  text-align: center;
  color: white;
  padding: 40px;
  font-size: 1.2rem;
}

.error {
  background: #fee;
  color: #c33;
  padding: 15px;
  border-radius: 8px;
  margin: 20px 0;
}

@media (max-width: 768px) {
  .header h1 {
    font-size: 1.8rem;
  }

  .summary-grid {
    grid-template-columns: 1fr;
  }
}
</style>


