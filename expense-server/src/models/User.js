import mongoose from 'mongoose'

const userSchema = new mongoose.Schema(
  {
    name: { type: String, required: true, trim: true },
    email: { type: String, required: true, trim: true, lowercase: true },
    upiId: { type: String, trim: true, default: '' },
  },
  { timestamps: true }
)

userSchema.index({ email: 1 }, { unique: true })

export default mongoose.model('User', userSchema)
