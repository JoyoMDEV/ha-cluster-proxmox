import amqp from 'amqplib'
import type { User } from '~/types'
import { trace, context, propagation, SpanStatusCode } from '@opentelemetry/api'

let channel: amqp.Channel | null = null
let connection: amqp.Connection | null = null
let isConnecting = false
let connectionPromise: Promise<amqp.Channel> | null = null

const MAX_RETRY_ATTEMPTS = 3
const RETRY_DELAY_MS = 1000

const tracer = trace.getTracer('webapp-rabbitmq')

// Structured logger helper
function log(level: string, msg: string, extra: Record<string, unknown> = {}) {
  const activeSpan = trace.getActiveSpan()
  const spanContext = activeSpan?.spanContext()
  
  const logEntry = {
    timestamp: new Date().toISOString(),
    level,
    msg,
    service: process.env.OTEL_SERVICE_NAME || 'webapp',
    component: 'rabbitmq',
    ...extra,
    ...(spanContext ? { traceId: spanContext.traceId, spanId: spanContext.spanId } : {}),
  }
  
  console.log(JSON.stringify(logEntry))
}

async function createConnection(): Promise<amqp.Connection> {
  const config = useRuntimeConfig()
  const rabbitUrl = `amqp://${config.rabbitmqUser}:${config.rabbitmqPass}@${config.rabbitmqHost}:${config.rabbitmqPort}`
  
  return amqp.connect(rabbitUrl, {
    heartbeat: 60,
    timeout: 30000
  })
}

async function setupChannel(conn: amqp.Connection): Promise<amqp.Channel> {
  const config = useRuntimeConfig()
  const ch = await conn.createChannel()
  
  // Prefetch limitieren um Memory-Spikes zu vermeiden
  await ch.prefetch(10)
  
  await ch.assertQueue(config.rabbitmqQueue || 'customers', { 
    durable: true,
    arguments: {
      'x-queue-type': 'quorum'
    }
  })
  
  return ch
}

function cleanup() {
  channel = null
  connection = null
  isConnecting = false
  connectionPromise = null
}

async function initializeConnection(): Promise<amqp.Channel> {
  try {
    connection = await createConnection()
    
    connection.on('error', (err) => {
      log('error', 'RabbitMQ connection error', { error: err.message })
      cleanup()
    })
    
    connection.on('close', () => {
      log('warn', 'RabbitMQ connection closed, will reconnect on next request')
      cleanup()
    })
    
    channel = await setupChannel(connection)
    
    channel.on('error', (err) => {
      log('error', 'RabbitMQ channel error', { error: err.message })
      channel = null
    })
    
    channel.on('close', () => {
      log('warn', 'RabbitMQ channel closed')
      channel = null
    })
    
    log('info', 'Connected to RabbitMQ')
    return channel
    
  } catch (err) {
    cleanup()
    throw err
  }
}

export async function getRabbitChannel(): Promise<amqp.Channel> {
  // Bestehenden Channel zurückgeben
  if (channel) return channel
  
  // Wenn bereits eine Connection aufgebaut wird, auf diese warten
  // Verhindert rekursive Aufrufe!
  if (isConnecting && connectionPromise) {
    return connectionPromise
  }
  
  isConnecting = true
  connectionPromise = initializeConnection()
  
  try {
    const ch = await connectionPromise
    isConnecting = false
    return ch
  } catch (err) {
    cleanup()
    throw err
  }
}

export async function publishCustomer(data: User, retryCount = 0): Promise<boolean> {
  const span = tracer.startSpan('rabbitmq.publish', {
    attributes: {
      'messaging.system': 'rabbitmq',
      'messaging.destination_kind': 'queue',
      'messaging.operation': 'send',
      'messaging.retry_count': retryCount,
      'customer.email': data.email,
      'customer.name': data.name,
    },
  })

  try {
    const ch = await getRabbitChannel()
    const config = useRuntimeConfig()
    
    // Inject trace context into message headers for propagation to consumer
    const headers: Record<string, string> = {}
    propagation.inject(context.active(), headers)
    
    const result = ch.sendToQueue(
      config.rabbitmqQueue || 'customers', 
      Buffer.from(JSON.stringify(data)), 
      { 
        persistent: true,
        headers, // Pass trace context to consumer
      }
    )
    
    // Wichtig: Bei Backpressure warten
    if (!result) {
      log('warn', 'RabbitMQ backpressure detected, waiting for drain')
      await new Promise<void>(resolve => ch.once('drain', resolve))
    }
    
    log('info', 'Customer published to queue', { 
      queue: config.rabbitmqQueue,
      email: data.email,
    })
    
    span.setStatus({ code: SpanStatusCode.OK })
    return true
    
  } catch (err) {
    const error = err as Error
    log('error', `Failed to publish message (attempt ${retryCount + 1})`, { 
      error: error.message,
      retryCount,
    })
    
    span.setStatus({ code: SpanStatusCode.ERROR, message: error.message })
    span.recordException(error)
    
    // Retry mit Limit
    if (retryCount < MAX_RETRY_ATTEMPTS) {
      span.end()
      await new Promise(resolve => setTimeout(resolve, RETRY_DELAY_MS * (retryCount + 1)))
      return publishCustomer(data, retryCount + 1)
    }
    
    throw err
  } finally {
    span.end()
  }
}

// Graceful Shutdown
export async function closeRabbitConnection(): Promise<void> {
  try {
    if (channel) {
      await channel.close()
    }
    if (connection) {
      await connection.close()
    }
    cleanup()
    log('info', 'RabbitMQ connection closed gracefully')
  } catch (err) {
    const error = err as Error
    log('error', 'Error closing RabbitMQ', { error: error.message })
    cleanup()
  }
}

// Process Shutdown Hooks
if (process.env.NODE_ENV === 'production') {
  process.on('SIGTERM', closeRabbitConnection)
  process.on('SIGINT', closeRabbitConnection)
}