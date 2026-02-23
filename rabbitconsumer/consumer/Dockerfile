FROM node:20-slim

# OpenSSL for Prisma
RUN apt-get update -y \
  && apt-get install -y openssl ca-certificates \
  && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Package.json kopieren und installieren
COPY package.json package-lock.json* ./
# RUN npm install

RUN npm install -g prisma@6.19.0

# # Prisma schema kopieren & Client generieren
COPY prisma ./prisma
RUN npx prisma generate

# # TypeScript Tools für Entwicklung
RUN npm install -g ts-node typescript

# # Type definitions installieren
RUN npm install --save-dev @types/amqplib @types/pg

RUN apt-get update -y && apt-get install -y netcat-openbsd && rm -rf /var/lib/apt/lists/*

# tsconfig.json und Sourcecode kopieren
COPY tsconfig.json ./
COPY src ./src

COPY entrypoint.sh ./entrypoint.sh
RUN chmod +x ./entrypoint.sh

CMD ["./entrypoint.sh"]