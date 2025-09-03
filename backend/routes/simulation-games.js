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

// Get click and match questions - returns one complete set (5 items)
router.get('/click-match', async (req, res) => {
  try {
    // First, get all available set numbers, then pick one randomly in JavaScript
    const setsResult = await pool.query(`
      SELECT DISTINCT set FROM click_match
    `)

    if (setsResult.rows.length === 0) {
      return res.status(404).json({ error: 'No click and match sets found' })
    }

    // Pick a random set from the available sets
    const availableSets = setsResult.rows.map(row => row.set)
    const randomIndex = Math.floor(Math.random() * availableSets.length)
    const setNumber = availableSets[randomIndex]

    //Get all items from that set
    const result = await pool.query(`
      SELECT * FROM click_match
      WHERE set = $1
      ORDER BY id
    `, [setNumber])


    if (result.rows.length === 0) {
      return res.status(404).json({ error: 'No items found for selected set' })
    }

    // Prepare the data for the game
    const items = result.rows.map(item => ({
      id: item.id,
      set: item.set,
      scenario: item.scenario,
      class: item.class
    }))


    // Create shuffled arrays for the game
    const scenarios = items.map(item => ({
      id: item.id,
      text: item.scenario
    }))

    const classes = [...items.map(item => ({
      id: item.id,
      text: item.class
    }))].sort(() => Math.random() - 0.5) // Shuffle the classes

    res.json({
      success: true,
      setNumber: setNumber,
      count: items.length,
      scenarios: scenarios,
      classes: classes,
      correctMatches: items.map(item => ({
        id: item.id,
        scenario: item.scenario,
        class: item.class
      }))
    })
  } catch (error) {
    console.error('Error fetching click and match questions:', error)
    res.status(500).json({ error: 'Failed to fetch click and match questions' })
  }
})

export default router
