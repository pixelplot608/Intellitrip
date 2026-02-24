import mongoose from 'mongoose'

const splitBetweenSchema = new mongoose.Schema(
  {
    userId: { type: mongoose.Schema.Types.ObjectId, ref: 'User', required: true },
    amountOwed: { type: Number, required: true, min: 0 },
  },
  { _id: false }
)

const expenseSchema = new mongoose.Schema(
  {
    tripId: { type: mongoose.Schema.Types.ObjectId, ref: 'Trip', required: true },
    amount: { type: Number, required: true, min: 0.01 },
    paidBy: { type: mongoose.Schema.Types.ObjectId, ref: 'User', required: true },
    splitBetween: [splitBetweenSchema],
    description: { type: String, trim: true, default: '' },
    category: { type: String, enum: ['hotel', 'food', 'travel', 'misc'], default: 'misc' },
    createdAt: { type: Date, default: Date.now },
  },
  { timestamps: true }
)

expenseSchema.index({ tripId: 1 })
expenseSchema.index({ paidBy: 1 })

export default mongoose.model('Expense', expenseSchema)
