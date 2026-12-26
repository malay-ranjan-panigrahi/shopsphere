# Stage 1: Build React application
FROM node:22-alpine AS builder

WORKDIR /app

COPY package.json package-lock.json ./

RUN npm ci

COPY . .

RUN npm run lint && npm run build


# Stage 2: Serve using Nginx
FROM nginx/nginx-unprivileged:stable-alpine

USER root

RUN apk add --no-cache --upgrade \
    busybox \
    busybox-binsh \
    ssl_client

USER 101

COPY nginx.conf /etc/nginx/conf.d/default.conf

COPY --from=builder /app/dist/ /usr/share/nginx/html/

EXPOSE 8080