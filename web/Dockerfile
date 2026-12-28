# Web image: a multi-stage build (FR-019). Build it from web/.

# Stage 1: build the React app
FROM node:24-alpine AS build
WORKDIR /app
COPY package.json package-lock.json ./
RUN npm ci
COPY . .
# The pipeline passes the tag or the short commit hash (FR-016)
ARG APP_VERSION=dev
ENV VITE_APP_VERSION=${APP_VERSION}
RUN npm run build

# Stage 2: only Nginx and the built files. node_modules stays in stage 1 (NFR-004).
FROM nginx:1.31-alpine
COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=build /app/dist /usr/share/nginx/html
EXPOSE 80
