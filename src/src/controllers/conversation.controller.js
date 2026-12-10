import Conversation from '../models/Conversation.js'
import { buildContext, getRecommendation } from '../services/modelClient.js'

// GET /api/conversations — list all conversations for the logged-in user
export async function listConversations(req, res) {
  const conversations = await Conversation.find({ userId: req.user.id })
    .select('title updatedAt createdAt')
    .sort({ updatedAt: -1 })
  res.json({ conversations })
}

// GET /api/conversations/:id — full message history of one conversation
export async function getConversation(req, res) {
  const conversation = await Conversation.findOne({ _id: req.params.id, userId: req.user.id })
  if (!conversation) return res.status(404).json({ error: 'Conversation not found' })
  res.json({ conversation })
}

// POST /api/conversations — start a new conversation with the first message
export async function createConversation(req, res) {
  const { text } = req.body
  if (!text?.trim()) return res.status(400).json({ error: 'text is required' })

  // Ask the model FIRST. If it fails, nothing is saved (no half-empty chats).
  const { summary, standards } = await getRecommendation({ query: text, context: text })

  const conversation = await Conversation.create({
    userId: req.user.id,
    title: text.slice(0, 60),
    messages: [
      { role: 'user', text },
      { role: 'assistant', text: summary, results: standards },
    ],
  })

  res.status(201).json({ conversation })
}

// POST /api/conversations/:id/messages — follow-up message in an existing conversation
export async function addMessage(req, res) {
  const { text } = req.body
  if (!text?.trim()) return res.status(400).json({ error: 'text is required' })

  const conversation = await Conversation.findOne({ _id: req.params.id, userId: req.user.id })
  if (!conversation) return res.status(404).json({ error: 'Conversation not found' })

  conversation.messages.push({ role: 'user', text })

  // pass recent history as context so follow-ups are understood correctly
  const context = buildContext(conversation.messages)
  const { summary, standards } = await getRecommendation({ query: text, context })

  const assistantMessage = { role: 'assistant', text: summary, results: standards }
  conversation.messages.push(assistantMessage)
  await conversation.save()

  res.json({ message: assistantMessage, conversation })
}

// DELETE /api/conversations/:id — remove a conversation
export async function deleteConversation(req, res) {
  const result = await Conversation.deleteOne({ _id: req.params.id, userId: req.user.id })
  if (result.deletedCount === 0) return res.status(404).json({ error: 'Conversation not found' })
  res.json({ success: true })
}