# Multi-stage Dockerfile para el frontend Next.js (Grupo 5)
# Versión de Node fijada en 24 LTS (coincide con .nvmrc)

FROM node:24-alpine AS deps
WORKDIR /app

COPY package.json package-lock.json* ./
COPY ovenbird-react-1.0.0.tgz ./
RUN npm ci

FROM node:24-alpine AS builder
WORKDIR /app

ARG NEXT_PUBLIC_OVENBIRD_URL=http://localhost:4000
ARG NEXT_PUBLIC_PAIRING_CODES_PATH=/pairing-codes
ARG NEXT_PUBLIC_MOCK_MODE=false
ENV NEXT_PUBLIC_OVENBIRD_URL=$NEXT_PUBLIC_OVENBIRD_URL
ENV NEXT_PUBLIC_PAIRING_CODES_PATH=$NEXT_PUBLIC_PAIRING_CODES_PATH
ENV NEXT_PUBLIC_MOCK_MODE=$NEXT_PUBLIC_MOCK_MODE
ENV NEXT_TELEMETRY_DISABLED=1

COPY --from=deps /app/node_modules ./node_modules
COPY . .
RUN npm run build

FROM node:24-alpine AS runner
WORKDIR /app

ENV NODE_ENV=production
ENV NEXT_TELEMETRY_DISABLED=1
ENV PORT=3000
ENV HOSTNAME="0.0.0.0"

RUN addgroup --system --gid 1001 nodejs && \
    adduser --system --uid 1001 nextjs

COPY --from=builder /app/public ./public
COPY --from=builder --chown=nextjs:nodejs /app/.next/standalone ./
COPY --from=builder --chown=nextjs:nodejs /app/.next/static ./.next/static

USER nextjs

EXPOSE 3000

CMD ["node", "server.js"]
