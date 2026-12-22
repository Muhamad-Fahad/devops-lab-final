// Auto-seed initial sports club players on first MongoDB startup
db = db.getSiblingDB("devops_db");

if (db.players.countDocuments({}) === 0) {
  db.players.insertMany([
    {
      name: "Fahad Saeed",
      email: "fahad.saeed@sports.org",
      sport: "Cricket",
      skill_level: "Advanced",
      slot: "Evening (05:00 PM - 07:00 PM)",
      notes: "Captain - Top order batsman & leg spinner",
      registered_at: new Date().toISOString().slice(0, 19).replace("T", " ")
    },
    {
      name: "Ali Hassan",
      email: "ali.hassan@sports.org",
      sport: "Football",
      skill_level: "Intermediate",
      slot: "Night Floodlight (08:00 PM - 10:00 PM)",
      notes: "Midfielder / Playmaker",
      registered_at: new Date().toISOString().slice(0, 19).replace("T", " ")
    },
    {
      name: "Zaid Khan",
      email: "zaid.khan@sports.org",
      sport: "Badminton",
      skill_level: "Advanced",
      slot: "Morning (07:00 AM - 09:00 AM)",
      notes: "Singles tournament participant",
      registered_at: new Date().toISOString().slice(0, 19).replace("T", " ")
    },
    {
      name: "Usman Tariq",
      email: "usman.tariq@sports.org",
      sport: "Basketball",
      skill_level: "Beginner",
      slot: "Weekend Tournaments",
      notes: "Joining introductory basketball clinic",
      registered_at: new Date().toISOString().slice(0, 19).replace("T", " ")
    }
  ]);
  print("Seeded 4 initial players into devops_db.players");
} else {
  print("Collection devops_db.players already contains data; skipping seed.");
}
