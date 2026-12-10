import mongoose from 'mongoose'

const standardResultSchema = new mongoose.Schema(
  {
    id: String, 
    title: String,
    match: Number, 
    version: String,
    allied: [String],
    certification: String,
  },
  { _id: false }
)

const messageSchema = new mongoose.Schema(
  {
    role: { type: String, enum: ['user', 'assistant'], required: true },
    text: { type: String, required: true },
    results: [standardResultSchema], 
  },
  { timestamps: true }
)

const conversationSchema = new mongoose.Schema(
  {
    userId: { type: mongoose.Schema.Types.ObjectId, ref: 'User', required: true, index: true },
    title: { type: String, required: true },
    messages: [messageSchema],
  },
  { timestamps: true }
)

export default mongoose.model('Conversation', conversationSchema)
