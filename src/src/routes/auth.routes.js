import { Router } from 'express'
import cors from 'cors'
import { signup, login, me } from '../controllers/auth.controller.js'
import { authMiddleware } from '../middleware/auth.middleware.js'

const router = Router()

// FIXED: Mount explicit, local-network-permissive CORS settings onto this router instance
router.use(cors({
  origin: '*',
  methods: ['GET', 'POST', 'PUT', 'DELETE', 'OPTIONS'],
  allowedHeaders: ['Content-Type', 'Authorization', 'X-Requested-With', 'Accept'],
  credentials: true
}))

// FIXED: Explicitly handle path-to-regexp v8 preflight options for this router block
router.options('{/*any}', cors())

router.post('/signup', signup)
router.post('/login', login)
router.get('/me', authMiddleware, me)

export default router
