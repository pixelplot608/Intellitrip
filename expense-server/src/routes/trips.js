import express from "express";
import Trip from "../models/Trip.js";
import User from "../models/User.js";
import { validateCreateTrip, validateJoinTrip } from "../middleware/validate.js";

const router = express.Router();

router.post("/create", validateCreateTrip, async (req, res, next) => {
  try {
    const tripName = req.body.tripName;
    const createdBy = req.body.createdBy;
    const creator = await User.findById(createdBy);
    if (!creator) return res.status(404).json({ error: "User not found" });
    const trip = await Trip.create({ tripName: tripName.trim(), createdBy, members: [createdBy] });
    await trip.populate(["createdBy", "members"]);
    res.status(201).json(trip);
  } catch (e) {
    next(e);
  }
});

router.get("/:tripId", async (req, res, next) => {
  try {
    const trip = await Trip.findById(req.params.tripId).populate("createdBy members");
    if (!trip) return res.status(404).json({ error: "Trip not found" });
    res.json(trip);
  } catch (e) {
    next(e);
  }
});

router.post("/:tripId/join", validateJoinTrip, async (req, res, next) => {
  try {
    const trip = await Trip.findById(req.params.tripId);
    if (!trip) return res.status(404).json({ error: "Trip not found" });
    const userId = req.body.userId;
    const user = await User.findById(userId);
    if (!user) return res.status(404).json({ error: "User not found" });
    const already = trip.members.some(function (m) { return m.toString() === userId; });
    if (already) return res.json(await Trip.findById(trip._id).populate("createdBy members"));
    trip.members.push(userId);
    await trip.save();
    await trip.populate(["createdBy", "members"]);
    res.json(trip);
  } catch (e) {
    next(e);
  }
});

export default router;
