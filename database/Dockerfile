# Database Dockerfile - MongoDB 7.0 with Auto-Seed Script
FROM mongo:7.0

# Copy initialization script to seed devops_db.players on first boot
COPY init-mongo.js /docker-entrypoint-initdb.d/init-mongo.js

# Expose default MongoDB port
EXPOSE 27017
