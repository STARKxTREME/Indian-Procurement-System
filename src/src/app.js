// src/app.js
import express from 'express'
import cors from 'cors'
import authRoutes from './routes/auth.routes.js'
import conversationRoutes from './routes/conversation.routes.js'

const app = express()

// 1. GLOBAL WILDCARD CORS BYPASS (Applies to all inbound LAN traffic)
app.use(cors({
  origin: '*',
  methods: ['GET', 'POST', 'PUT', 'DELETE', 'OPTIONS'],
  allowedHeaders: ['Content-Type', 'Authorization', 'X-Requested-With', 'Accept'],
  credentials: true
}))

// 2. FORCE EXPLICIT HEADERS MANIPULATION ON EVERY SINGLE RESPONSE
app.use((req, res, next) => {
  res.header('Access-Control-Allow-Origin', '*');
  res.header('Access-Control-Allow-Methods', 'GET, POST, PUT, DELETE, OPTIONS');
  res.header('Access-Control-Allow-Headers', 'Content-Type, Authorization, X-Requested-With, Accept');
  
  // Intercept preflight OPTIONS request method instantly and hand back a successful 200/204 signature
  if (req.method === 'OPTIONS') {
    return res.sendStatus(200);
  }
  next();
});

app.use(express.json())

app.get('/api/health', (req, res) => res.json({ status: 'ok' }))

app.use('/api/auth', authRoutes)
app.use('/api/conversations', conversationRoutes)

// path-to-regexp v8 catch-all safety parameter syntax for 404 fallbacks
app.use('{/*any}', (req, res) => {
  res.status(404).json({ error: 'Endpoint routing target not found on this microservice node.' })
})

app.use((err, req, res, next) => {
  console.error(err)
  const status = err.status || 500
  res.status(status).json({ error: err.status ? err.message : 'Internal server error' })
})

export default app
