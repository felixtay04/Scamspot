import 'dotenv/config'
import express from 'express'
import cors from 'cors'
import scamDetectionRoutes from './routes/scam-detection.js'
import simulationGamesRoutes from './routes/simulation-games.js'

const app = express()
const port = process.env.PORT || 3000


app.use(cors({
  origin: [
    process.env.FRONTEND_URL || 'https://scamspot.page',
    'https://main.d3fekirfq4nkfc.amplifyapp.com',
    'http://localhost:8080',
    'http://localhost:3000',
    'http://localhost:5173'
  ],
  credentials: true
}))

app.use(express.json())

// Health check endpoint (useful for load balancer)
app.get('/health', (req, res) => {
  res.status(200).json({ status: 'OK', timestamp: new Date().toISOString() })
})

app.get('/', (req, res) => {
  res.send('Hello from Node.js!')
})

// Use the scam detection routes
app.use('/api/scam-detection', scamDetectionRoutes)

// Use the simulation games routes
app.use('/api/simulation-games', simulationGamesRoutes)

// Error handling middleware
app.use((err, req, res, next) => {
  console.error(err.stack)
  res.status(500).json({ error: 'Something went wrong!' })
})

// Listen on all interfaces for Elastic Beanstalk
app.listen(port, '0.0.0.0', () => {
  console.log(`Server is running on port ${port}`)
})

