FROM node:20-alpine

WORKDIR /app

COPY package.json package-lock.json* ./
RUN --mount=type=cache,target=/root/.npm \
    npm install --quiet --no-audit --no-fund

COPY public/ ./public/
COPY src/ ./src/

EXPOSE 3000

CMD ["npm", "start"]
