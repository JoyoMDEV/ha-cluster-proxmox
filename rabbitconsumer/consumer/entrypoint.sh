#!/bin/sh
set -e

echo "⚙️  Waiting for database to be reachable..."
until nc -z -v -w30 postgres 5432
do
  echo "⏳ Waiting for Postgres..."
  sleep 2
done

echo "⚙️  Running Prisma migrations..."
npx prisma migrate deploy --schema ./prisma/schema.prisma

echo "🚀  Starting consumer..."
exec ts-node -P tsconfig.json src/consumer.ts