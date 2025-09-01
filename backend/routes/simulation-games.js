import express from 'express'
import pool from '../config/database.js'

const router = express.Router()

router.get('/test', (req, res) => {
  res.json({ message: 'Route is working!' })
})

// Get 10 random true/false questions
router.get('/true-false', async (req, res) => {
  try {
    const result = await pool.query(`
      SELECT * FROM true_false
      ORDER BY RANDOM()
      LIMIT 10
    `)

    res.json({
      success: true,
      count: result.rows.length,
      questions: result.rows
    })
  } catch (error) {
    console.error('Error fetching true/false questions:', error)
    res.status(500).json({ error: 'Failed to fetch true/false questions' })
  }
})

export default router
