import mongoose from 'mongoose'

const standardSchema = new mongoose.Schema(
  {
    isNumber: { type: String, required: true, unique: true },
    title: { type: String, required: true },
    latestVersion: String,
    amendments: [String],
    alliedStandards: [String],
    certification: String,
    category: String,
  },
  { timestamps: true }
)

export default mongoose.model('Standard', standardSchema)
