# Frontend Dockerfile - Nginx Alpine serving Apex Sports Club UI
FROM nginx:1.27-alpine

# Default backend host for Docker Compose (overridden to backend-service in Kubernetes)
ENV BACKEND_HOST=backend

# Copy Nginx reverse-proxy template (auto-rendered via envsubst by nginx entrypoint)
COPY nginx.conf.template /etc/nginx/templates/default.conf.template

# Copy frontend static files
COPY index.html /usr/share/nginx/html/index.html
COPY css/ /usr/share/nginx/html/css/
COPY js/ /usr/share/nginx/html/js/

EXPOSE 80

HEALTHCHECK --interval=30s --timeout=5s --start-period=5s --retries=3 \
  CMD wget -q --spider http://127.0.0.1/ || exit 1
