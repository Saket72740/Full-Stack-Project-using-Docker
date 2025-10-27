# build stage
FROM node:latest AS build

WORKDIR /app

COPY frontend/package*.json ./

RUN npm install

COPY frontend/ .
RUN npm run build

# # production stage: serve with nginx
FROM nginx:alpine
COPY --from=build /app/build /usr/share/nginx/html
# # Nginx will serve static and proxy /api to backend via nginx conf
COPY ../nginx/default.conf /etc/nginx/conf.d/default.conf
EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]