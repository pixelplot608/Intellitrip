import mongoose from 'mongoose'

const tripSchema = new mongoose.Schema(
  {
    tripName: { type: String, required: true, trim: true },
    createdBy: { type: mongoose.Schema.Types.ObjectId, ref: 'User', required: true },
    members: [{ type: mongoose.Schema.Types.ObjectId, ref: 'User' }],
    createdAt: { type: Date, default: Date.now },
  },
  { timestamps: true }
)

tripSchema.index({ createdBy: 1 })
tripSchema.index({ members: 1 })

export default mongoose.model('Trip', tripSchema)
