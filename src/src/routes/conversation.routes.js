import { Router } from 'express'
import {
  listConversations,
  getConversation,
  createConversation,
  addMessage,
  deleteConversation,
} from '../controllers/conversation.controller.js'
import { authMiddleware } from '../middleware/auth.middleware.js'

const router = Router()

router.use(authMiddleware) 

router.get('/', listConversations)
router.get('/:id', getConversation)
router.post('/', createConversation)
router.post('/:id/messages', addMessage)
router.delete('/:id', deleteConversation)

export default router