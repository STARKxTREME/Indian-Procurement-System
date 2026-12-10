import dotenv from 'dotenv'

dotenv.config({ override: true })

const { default: app } = await import('./src/app.js')
const { connectDB } = await import('./src/config/db.js')

const PORT = process.env.PORT || 5002

console.log(`MODEL_SERVICE_URL = ${process.env.MODEL_SERVICE_URL}`)

connectDB().then(() => {
  app.listen(PORT, () => {
    console.log(`IPS backend running on port ${PORT}`)
  })
})