"""
Curated attractions and time-slot templates per destination.
Used by the itinerary generator to build day-wise plans.
Real place names and restaurants for jury-ready, realistic itineraries.
"""
from typing import Any

# Real attractions and restaurants per destination (name, area, category/cuisine, why)
REAL_ATTRACTIONS: dict[str, list[dict[str, Any]]] = {
    "goa": [
        {"name": "Baga Beach", "area": "North Goa", "category": "beach", "description": "Top-rated beach, best morning crowd window", "why": "Top-rated beach; best morning crowd window."},
        {"name": "Calangute Beach", "area": "North Goa", "category": "beach", "description": "Popular beach, water sports", "why": "Highly reviewed on Google; ideal for morning activities."},
        {"name": "Fort Aguada", "area": "North Goa", "category": "heritage", "description": "Historic Portuguese fort, scenic views", "why": "Top-rated tourist attraction; historic Portuguese fort with scenic views."},
        {"name": "Chapora Fort", "area": "North Goa", "category": "heritage", "description": "Sunset point, Dil Chahta Hai fame", "why": "Sunset timing match; iconic film location, 15 min from Baga."},
        {"name": "Dudhsagar Falls", "area": "Goa interior", "category": "nature", "description": "Majestic waterfall, trek option", "why": "Top-rated nature experience; best visited in morning."},
        {"name": "Basilica of Bom Jesus", "area": "Old Goa", "category": "heritage", "description": "UNESCO site, Baroque church", "why": "UNESCO World Heritage site; near previous location (travel optimized)."},
        {"name": "Anjuna Beach", "area": "North Goa", "category": "beach", "description": "Flea market, hippie vibe", "why": "Highly reviewed; good for afternoon, near North Goa cluster."},
        {"name": "Candolim Beach", "area": "North Goa", "category": "beach", "description": "Long stretch, quieter", "why": "Best time slot (low crowd window); quieter than Baga."},
        {"name": "Colva Beach", "area": "South Goa", "category": "beach", "description": "White sand, family-friendly", "why": "Top-rated beach in South Goa; family-friendly."},
        {"name": "Reis Magos Fort", "area": "North Goa", "category": "heritage", "description": "Restored fort, river views", "why": "Historic fort; scenic views, 15 min travel from Candolim."},
    ],
    "kerala": [
        {"name": "Alleppey Backwaters", "area": "Alleppey", "category": "nature", "description": "Houseboat cruise, palm-fringed canals", "why": "Top-rated tourist attraction; best morning or afternoon slot."},
        {"name": "Fort Kochi", "area": "Kochi", "category": "heritage", "description": "Colonial architecture, Chinese nets", "why": "Highly reviewed; historic area, travel optimized."},
        {"name": "Tea Museum Munnar", "area": "Munnar", "category": "nature", "description": "Tea estates, factory tour", "why": "Top-rated; morning activity suitability."},
        {"name": "Eravikulam National Park", "area": "Munnar", "category": "nature", "description": "Nilgiri Tahr, grasslands", "why": "Best time slot (low crowd window); wildlife viewing."},
        {"name": "Mattupetty Dam", "area": "Munnar", "category": "nature", "description": "Scenic dam, boating", "why": "Near previous location (travel optimized); scenic views."},
        {"name": "Kovalam Beach", "area": "Kovalam", "category": "beach", "description": "Lighthouse Beach, Ayurveda", "why": "Top-rated beach; best morning crowd window."},
        {"name": "Kathakali Centre Kochi", "area": "Kochi", "category": "culture", "description": "Traditional dance show", "why": "Evening cultural show; highly reviewed."},
        {"name": "Wayanad Hills", "area": "Wayanad", "category": "nature", "description": "Waterfalls, trekking", "why": "Nature experience; morning activity suitability."},
    ],
    "karnataka": [
        {"name": "Hampi Ruins", "area": "Hampi", "category": "heritage", "description": "UNESCO site, Vijayanagara ruins", "why": "UNESCO World Heritage site; top-rated tourist attraction."},
        {"name": "Mysore Palace", "area": "Mysore", "category": "heritage", "description": "Royal palace, illuminated evenings", "why": "Highly reviewed; best evening timing for illumination."},
        {"name": "Coorg Coffee Plantation", "area": "Coorg", "category": "nature", "description": "Estate tour, coffee tasting", "why": "Morning activity suitability; low crowd window."},
        {"name": "Gokarna Beach", "area": "Gokarna", "category": "beach", "description": "Om Beach, Kudle", "why": "Top-rated beach; scenic, near temple town."},
        {"name": "Chikmagalur Hills", "area": "Chikmagalur", "category": "nature", "description": "Mullayanagiri, coffee", "why": "Near previous location (travel optimized); nature trek."},
    ],
    "chennai": [
        {"name": "Marina Beach", "area": "Triplicane", "category": "beach", "description": "Longest urban beach, sunset", "why": "Top-rated; best evening for sunset, travel optimized."},
        {"name": "Kapaleeshwarar Temple", "area": "Mylapore", "category": "heritage", "description": "Dravidian temple", "why": "Morning activity suitability; highly reviewed temple."},
        {"name": "Mahabalipuram", "area": "ECR", "category": "heritage", "description": "Shore Temple, UNESCO", "why": "UNESCO site; half-day trip, best morning slot."},
        {"name": "Fort St. George", "area": "Fort", "category": "heritage", "description": "British fort, museum", "why": "Historic fort; near Marina, 15 min travel."},
    ],
    "delhi": [
        {"name": "Red Fort", "area": "Old Delhi", "category": "heritage", "description": "Mughal fort, UNESCO", "why": "UNESCO site; top-rated tourist attraction, morning slot."},
        {"name": "India Gate", "area": "Central Delhi", "category": "heritage", "description": "War memorial, lawns", "why": "Evening timing match; iconic, 20 min from Connaught."},
        {"name": "Qutub Minar", "area": "South Delhi", "category": "heritage", "description": "Minaret, UNESCO", "why": "UNESCO site; best morning crowd window."},
        {"name": "Lotus Temple", "area": "South Delhi", "category": "culture", "description": "Bahai House of Worship", "why": "Near previous location (travel optimized); peaceful."},
        {"name": "Chandni Chowk", "area": "Old Delhi", "category": "market", "description": "Food and shopping", "why": "Highly reviewed; food and culture, afternoon fit."},
    ],
    "hyderabad": [
        {"name": "Charminar", "area": "Old City", "category": "heritage", "description": "Iconic monument", "why": "Top-rated tourist attraction; morning slot, low crowd."},
        {"name": "Golconda Fort", "area": "Hyderabad", "category": "heritage", "description": "Fort, sound and light", "why": "Historic fort; best evening for sound & light show."},
        {"name": "Ramoji Film City", "area": "Hyderabad", "category": "entertainment", "description": "Film sets, theme park", "why": "Full-day option; highly reviewed, travel optimized."},
        {"name": "Hussain Sagar", "area": "Central", "category": "nature", "description": "Lake, Buddha statue", "why": "Evening timing; scenic, near city center."},
    ],
    "munnar": [
        {"name": "Tea Museum", "area": "Munnar", "category": "nature", "description": "Tea estates, factory tour", "why": "Top-rated; morning activity suitability."},
        {"name": "Eravikulam National Park", "area": "Munnar", "category": "nature", "description": "Nilgiri Tahr", "why": "Best time slot (low crowd); wildlife."},
        {"name": "Echo Point", "area": "Munnar", "category": "nature", "description": "Scenic viewpoint", "why": "Near previous location; scenic, 15 min travel."},
        {"name": "Mattupetty Dam", "area": "Munnar", "category": "nature", "description": "Dam, boating", "why": "Highly reviewed; afternoon fit."},
    ],
    "bangalore": [
        {"name": "Cubbon Park", "area": "Central", "category": "park", "description": "Green lung, morning walk", "why": "Morning activity suitability; low crowd."},
        {"name": "Lalbagh Botanical Garden", "area": "South", "category": "park", "description": "Glass house, flowers", "why": "Top-rated park; near Cubbon, travel optimized."},
        {"name": "Bangalore Palace", "area": "Palace Grounds", "category": "heritage", "description": "Royal palace", "why": "Highly reviewed; heritage, 20 min from center."},
        {"name": "Nandi Hills", "area": "Day trip", "category": "nature", "description": "Sunrise point", "why": "Best time slot (sunrise); top-rated day trip."},
    ],
}

REAL_RESTAURANTS: dict[str, list[dict[str, Any]]] = {
    "goa": [
        {"name": "Gunpowder", "area": "Assagao", "cuisine": "Goan", "rating": "4.5★", "meal": "lunch", "why": "Top-rated Goan cuisine, 4.5★, near Baga Beach."},
        {"name": "Fisherman's Wharf", "area": "Cavelossim", "cuisine": "Seafood", "rating": "4.4★", "meal": "lunch", "why": "Seafood restaurant, 4.4★, walking distance from beach."},
        {"name": "Thalassa", "area": "Vagator", "cuisine": "Greek", "rating": "4.6★", "meal": "dinner", "why": "Highly reviewed; sunset views, popular for dinner."},
        {"name": "Britto's", "area": "Baga", "cuisine": "Seafood", "rating": "4.4★", "meal": "lunch", "why": "Seafood restaurant, 4.4★, walking distance from Baga Beach."},
        {"name": "Vinayak Family Restaurant", "area": "Assagao", "cuisine": "Indian", "rating": "4.5★", "meal": "lunch", "why": "Budget balanced option; top-rated local food."},
        {"name": "Souza Lobo", "area": "Calangute", "cuisine": "Goan", "rating": "4.3★", "meal": "dinner", "why": "Goan cuisine, 4.3★, near Calangute Beach."},
        {"name": "Pousada by the Beach", "area": "Candolim", "cuisine": "Continental", "rating": "4.5★", "meal": "dinner", "why": "Beachfront dining; ideal evening slot."},
        {"name": "Mum's Kitchen", "area": "Panjim", "cuisine": "Goan", "rating": "4.6★", "meal": "dinner", "why": "Top-rated Goan; authentic recipes, highly reviewed."},
    ],
    "kerala": [
        {"name": "Dal Roti", "area": "Kochi", "cuisine": "North Indian", "rating": "4.4★", "meal": "lunch", "why": "Top-rated North Indian, 4.4★, near Fort Kochi."},
        {"name": "Fort House Restaurant", "area": "Kochi", "cuisine": "Kerala", "rating": "4.5★", "meal": "dinner", "why": "Waterfront dining; Kerala cuisine, highly reviewed."},
        {"name": "Saravana Bhavan", "area": "Munnar", "cuisine": "South Indian", "rating": "4.2★", "meal": "lunch", "why": "Budget balanced option; near Tea Museum."},
    ],
    "karnataka": [
        {"name": "Rameshwaram Cafe", "area": "Bangalore", "cuisine": "South Indian", "rating": "4.5★", "meal": "breakfast", "why": "Top-rated South Indian breakfast; highly reviewed."},
        {"name": "MTR", "area": "Bangalore", "cuisine": "South Indian", "rating": "4.6★", "meal": "lunch", "why": "Iconic Bangalore lunch; 4.6★, budget balanced."},
    ],
    "chennai": [
        {"name": "Saravana Bhavan", "area": "T Nagar", "cuisine": "South Indian", "rating": "4.4★", "meal": "lunch", "why": "Top-rated South Indian, 4.4★, near shopping."},
        {"name": "Dakshin", "area": "ITC Grand Chola", "cuisine": "South Indian", "rating": "4.6★", "meal": "dinner", "why": "Premium South Indian; highly reviewed, special occasion."},
    ],
    "delhi": [
        {"name": "Paranthe Wali Gali", "area": "Chandni Chowk", "cuisine": "North Indian", "rating": "4.3★", "meal": "lunch", "why": "Iconic street food; near Red Fort, budget option."},
        {"name": "Indian Accent", "area": "Delhi", "cuisine": "Indian", "rating": "4.8★", "meal": "dinner", "why": "Top-rated fine dining; highly reviewed."},
    ],
    "hyderabad": [
        {"name": "Paradise Biryani", "area": "Secunderabad", "cuisine": "Biryani", "rating": "4.5★", "meal": "lunch", "why": "Iconic Hyderabadi biryani; 4.5★, top-rated."},
        {"name": "Chutneys", "area": "Banjara Hills", "cuisine": "South Indian", "rating": "4.4★", "meal": "breakfast", "why": "Top-rated breakfast; near Hussain Sagar."},
    ],
    "munnar": [
        {"name": "Saravana Bhavan", "area": "Munnar", "cuisine": "South Indian", "rating": "4.2★", "meal": "lunch", "why": "Budget balanced; near Tea Museum."},
    ],
    "bangalore": [
        {"name": "MTR", "area": "Lalbagh", "cuisine": "South Indian", "rating": "4.6★", "meal": "breakfast", "why": "Iconic Bangalore breakfast; 4.6★."},
        {"name": "Toit", "area": "Indiranagar", "cuisine": "Continental", "rating": "4.5★", "meal": "dinner", "why": "Pub street favourite; highly reviewed."},
    ],
}

# Destination key: lowercase. Each has top_places, default_slots (time + type), and optional real_attractions/real_restaurants.
DESTINATION_ATTRACTIONS: dict[str, dict[str, Any]] = {
    "goa": {
        "about": "Beaches, nightlife, and Portuguese heritage",
        "top_places": ["Baga Beach", "Fort Aguada", "Calangute", "Dudhsagar Falls", "Anjuna Flea Market", "Chapora Fort"],
        "activities_by_interest": {
            "beach": ["Beach morning", "Water sports", "Sunset at beach"],
            "culture": ["Old Goa churches", "Fort Aguada", "Museum"],
            "nightlife": ["Beach shacks", "Club/bar", "Night market"],
            "nature": ["Dudhsagar trip", "Spice plantation", "Bird watching"],
        },
        "default_slots": [
            {"time_slot": "09:00-12:00", "type": "outdoor", "suggestions": ["Beach / Fort / Sightseeing"]},
            {"time_slot": "12:00-14:00", "type": "break", "suggestions": ["Lunch"]},
            {"time_slot": "14:00-17:00", "type": "outdoor", "suggestions": ["Water sports / Museum / Market"]},
            {"time_slot": "17:00-20:00", "type": "outdoor", "suggestions": ["Sunset point", "Beach walk"]},
            {"time_slot": "20:00+", "type": "evening", "suggestions": ["Dinner", "Nightlife"]},
        ],
    },
    "kerala": {
        "about": "Backwaters, hills, and nature",
        "top_places": ["Munnar", "Alleppey", "Kochi", "Thekkady", "Kovalam", "Wayanad"],
        "activities_by_interest": {
            "nature": ["Backwaters", "Tea gardens", "Wildlife sanctuary"],
            "culture": ["Kathakali", "Kochi Fort", "Temples"],
            "relaxation": ["Houseboat", "Ayurveda", "Beach"],
        },
        "default_slots": [
            {"time_slot": "08:00-11:00", "type": "outdoor", "suggestions": ["Hill station / Backwaters / Sightseeing"]},
            {"time_slot": "11:00-13:00", "type": "break", "suggestions": ["Lunch"]},
            {"time_slot": "13:00-17:00", "type": "outdoor", "suggestions": ["Plantation / Wildlife / Beach"]},
            {"time_slot": "17:00-20:00", "type": "outdoor", "suggestions": ["Sunset", "Cultural show"]},
            {"time_slot": "20:00+", "type": "evening", "suggestions": ["Dinner"]},
        ],
    },
    "karnataka": {
        "about": "Hill stations, heritage, and beaches",
        "top_places": ["Coorg", "Hampi", "Gokarna", "Mysore Palace", "Bangalore", "Chikmagalur"],
        "activities_by_interest": {
            "heritage": ["Hampi ruins", "Mysore Palace", "Temples"],
            "nature": ["Coorg", "Chikmagalur", "Waterfalls"],
            "beach": ["Gokarna", "Murudeshwar"],
        },
        "default_slots": [
            {"time_slot": "08:00-12:00", "type": "outdoor", "suggestions": ["Heritage / Hills / Beach"]},
            {"time_slot": "12:00-14:00", "type": "break", "suggestions": ["Lunch"]},
            {"time_slot": "14:00-18:00", "type": "outdoor", "suggestions": ["Sightseeing", "Trek / Beach"]},
            {"time_slot": "18:00-21:00", "type": "evening", "suggestions": ["Local market", "Dinner"]},
        ],
    },
    "bangalore": {
        "about": "Tech hub, parks, and food",
        "top_places": ["Cubbon Park", "Lalbagh", "Bangalore Palace", "Nandi Hills", "Commercial Street"],
        "activities_by_interest": {
            "nature": ["Cubbon Park", "Lalbagh", "Nandi Hills"],
            "culture": ["Bangalore Palace", "Museums", "Temples"],
            "food": ["Food tour", "Cafes", "Street food"],
        },
        "default_slots": [
            {"time_slot": "09:00-12:00", "type": "outdoor", "suggestions": ["Park / Palace / Nandi Hills"]},
            {"time_slot": "12:00-14:00", "type": "break", "suggestions": ["Lunch"]},
            {"time_slot": "14:00-18:00", "type": "outdoor", "suggestions": ["Sightseeing", "Shopping"]},
            {"time_slot": "18:00+", "type": "evening", "suggestions": ["Dinner", "Pub street"]},
        ],
    },
    "chennai": {
        "about": "Temples, beaches, and culture",
        "top_places": ["Marina Beach", "Kapaleeshwarar Temple", "Mahabalipuram", "Covelong", "Fort St. George"],
        "activities_by_interest": {
            "culture": ["Temples", "Mahabalipuram", "Museums"],
            "beach": ["Marina", "Covelong", "ECR"],
        },
        "default_slots": [
            {"time_slot": "08:00-11:00", "type": "outdoor", "suggestions": ["Temple / Beach / Heritage"]},
            {"time_slot": "11:00-13:00", "type": "break", "suggestions": ["Lunch"]},
            {"time_slot": "13:00-17:00", "type": "outdoor", "suggestions": ["Mahabalipuram / Beach"]},
            {"time_slot": "17:00+", "type": "evening", "suggestions": ["Marina sunset", "Dinner"]},
        ],
    },
    "delhi": {
        "about": "Monuments, markets, and food",
        "top_places": ["Red Fort", "India Gate", "Qutub Minar", "Lotus Temple", "Chandni Chowk", "Akshardham"],
        "activities_by_interest": {
            "heritage": ["Red Fort", "Qutub Minar", "Humayun's Tomb"],
            "culture": ["Lotus Temple", "Akshardham", "Museums"],
            "food": ["Chandni Chowk", "Street food", "Paranthe wali"],
        },
        "default_slots": [
            {"time_slot": "09:00-12:00", "type": "outdoor", "suggestions": ["Monument / Temple"]},
            {"time_slot": "12:00-14:00", "type": "break", "suggestions": ["Lunch"]},
            {"time_slot": "14:00-18:00", "type": "outdoor", "suggestions": ["Market / Museum"]},
            {"time_slot": "18:00+", "type": "evening", "suggestions": ["India Gate", "Dinner"]},
        ],
    },
    "hyderabad": {
        "about": "Heritage and biryani",
        "top_places": ["Charminar", "Golconda Fort", "Ramoji Film City", "Hussain Sagar", "Salar Jung Museum"],
        "activities_by_interest": {
            "heritage": ["Charminar", "Golconda", "Qutb Shahi tombs"],
            "food": ["Biryani", "Iranian chai", "Street food"],
        },
        "default_slots": [
            {"time_slot": "09:00-12:00", "type": "outdoor", "suggestions": ["Charminar / Golconda"]},
            {"time_slot": "12:00-14:00", "type": "break", "suggestions": ["Biryani"]},
            {"time_slot": "14:00-18:00", "type": "outdoor", "suggestions": ["Fort / Museum / Film City"]},
            {"time_slot": "18:00+", "type": "evening", "suggestions": ["Hussain Sagar", "Dinner"]},
        ],
    },
    "munnar": {
        "about": "Tea gardens and hills",
        "top_places": ["Tea Museum", "Eravikulam", "Mattupetty Dam", "Echo Point", "Top Station"],
        "activities_by_interest": {
            "nature": ["Tea estates", "Eravikulam", "Dams"],
            "relaxation": ["Resort", "Tea tasting", "Trek"],
        },
        "default_slots": [
            {"time_slot": "08:00-12:00", "type": "outdoor", "suggestions": ["Tea gardens", "Eravikulam"]},
            {"time_slot": "12:00-14:00", "type": "break", "suggestions": ["Lunch"]},
            {"time_slot": "14:00-18:00", "type": "outdoor", "suggestions": ["Dam", "Echo Point", "Trek"]},
            {"time_slot": "18:00+", "type": "evening", "suggestions": ["Resort", "Dinner"]},
        ],
    },
}

# Lat/lon for weather API (approximate city/destination center)
DESTINATION_COORDINATES: dict[str, tuple[float, float]] = {
    "goa": (15.2993, 74.1240),
    "kerala": (10.8505, 76.2711),
    "karnataka": (12.9716, 77.5946),
    "bangalore": (12.9716, 77.5946),
    "chennai": (13.0827, 80.2707),
    "delhi": (28.7041, 77.1025),
    "hyderabad": (17.3850, 78.4867),
    "munnar": (10.0889, 77.0595),
}


def get_destination_data(destination: str) -> dict[str, Any] | None:
    """Return curated data for destination or None if unknown. Injects real_attractions and real_restaurants."""
    key = destination.strip().lower()
    data = DESTINATION_ATTRACTIONS.get(key)
    if data is None:
        return None
    data = dict(data)
    data["real_attractions"] = REAL_ATTRACTIONS.get(key, [])
    data["real_restaurants"] = REAL_RESTAURANTS.get(key, [])
    return data


def get_coordinates(destination: str) -> tuple[float, float] | None:
    """Return (lat, lon) for destination or None."""
    key = destination.strip().lower()
    return DESTINATION_COORDINATES.get(key)
