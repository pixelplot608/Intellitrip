import mongoose from 'mongoose'

const settlementSchema = new mongoose.Schema(
  {
    tripId: { type: mongoose.Schema.Types.ObjectId, ref: 'Trip', required: true },
    fromUser: { type: mongoose.Schema.Types.ObjectId, ref: 'User', required: true },
    toUser: { type: mongoose.Schema.Types.ObjectId, ref: 'User', required: true },
    amount: { type: Number, required: true, min: 0.01 },
    settledAt: { type: Date, default: Date.now },
  },
  { timestamps: true }
)

settlementSchema.index({ tripId: 1 })

export default mongoose.model('Settlement', settlementSchema)
