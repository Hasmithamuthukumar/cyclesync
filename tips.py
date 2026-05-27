PHASE_TIPS = {
    "menstrual": {
        "title": "🩸 Menstrual Phase (Day 1–5)",
        "color": "#ffcdd2",
        "notification": "You are in your Menstrual Phase. Rest well. Avoid heavy exercise. Eat iron-rich foods like spinach and dates. Be kind to yourself 💗",
        "tips": [
            "Rest as much as possible",
            "Use a heating pad for cramps",
            "Eat iron-rich foods: spinach, dates, jaggery",
            "Drink warm water and herbal teas",
            "Avoid caffeine and cold drinks",
            "Light walking is okay — no intense workouts",
        ]
    },
    "follicular": {
        "title": "🌱 Follicular Phase (Day 6–13)",
        "color": "#f3e5f5",
        "notification": "You are in your Follicular Phase. Energy is rising! Great time to learn, exercise and socialise 💪",
        "tips": [
            "Energy is rising — start new tasks or habits",
            "Eat protein-rich foods: eggs, lentils, nuts",
            "Good phase for cardio and strength training",
            "Your focus and communication is at peak",
            "Take up challenging study or work",
        ]
    },
    "ovulation": {
        "title": "🌟 Ovulation Phase (Day 14–16)",
        "color": "#e8f5e9",
        "notification": "You are in your Ovulation Phase. Peak energy and confidence today! Best day for important tasks ✨",
        "tips": [
            "You are at peak energy and confidence!",
            "Best time for presentations and interviews",
            "Eat antioxidant foods: berries, tomatoes",
            "Great time for high-intensity workouts",
            "Stay extra hydrated today",
        ]
    },
    "luteal": {
        "title": "🌙 Luteal Phase (Day 17 onwards)",
        "color": "#fff9c4",
        "notification": "You are in your Luteal Phase. Don't overdo things. Rest more, eat magnesium-rich foods. Take it easy 🌸",
        "tips": [
            "You may feel tired or moody — totally normal",
            "Eat magnesium-rich foods: banana, dark chocolate",
            "Avoid salty and sugary foods",
            "Prioritise sleep — aim for 7 to 8 hours",
            "Gentle yoga helps with mood",
            "Don't overcommit — it is okay to say no",
        ]
    },
}

def get_phase_tips(phase):
    return PHASE_TIPS.get(phase, PHASE_TIPS["menstrual"])

def get_notification(phase):
    return PHASE_TIPS[phase]["notification"]