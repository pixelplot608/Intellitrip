import mongoose from 'mongoose'

const placeSchema = new mongoose.Schema({
  placeId: { type: String, required: true },
  name: { type: String, required: true },
  type: { type: String, enum: ['indoor', 'outdoor'], default: 'outdoor' },
  lat: { type: Number },
  lng: { type: Number },
  suggestedStart: { type: String },
  suggestedEnd: { type: String },
  durationMins: { type: Number, default: 60 },
  category: { type: String, default: 'attraction' },
  order: { type: Number, default: 0 },
}, { _id: false })

const changeRecordSchema = new mongoose.Schema({
  type: { type: String },
  placeId: String,
  placeName: String,
  reason: String,
  fromValue: mongoose.Schema.Types.Mixed,
  toValue: mongoose.Schema.Types.Mixed,
}, { _id: false })

const itinerarySchema = new mongoose.Schema({
  userId: { type: String, required: true },
  date: { type: Date, required: true },
  places: [placeSchema],
  optimized: { type: Boolean, default: false },
  reason: { type: String },
  riskScore: { type: Number, min: 0, max: 100 },
  weatherImpact: { type: String },
  trafficImpact: { type: String },
  capacityImpact: { type: String },
  changes: [changeRecordSchema],
  explanation: { type: String },
  indicators: {
    rainProbability: Number,
    temperature: Number,
    congestionLevel: String,
    crowdLevel: String,
    predictedUsage: Number,
  },
  createdAt: { type: Date, default: Date.now },
  updatedAt: { type: Date, default: Date.now },
}, { timestamps: true })

itinerarySchema.index({ userId: 1, date: 1 }, { unique: true })

export default mongoose.model('Itinerary', itinerarySchema)
