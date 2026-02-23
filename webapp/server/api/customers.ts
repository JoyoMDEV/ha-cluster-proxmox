import { publishCustomer } from '../utils/rabbitmq'
import type { User } from '~/types'
import { Pool } from 'pg'

// Singleton Pool mit ordentlichem Lifecycle Management
let pool: Pool | null = null
let poolInitializing = false

async function getPool(): Promise<Pool> {
  if (pool) return pool
  
  // Verhindere Race Conditions
  if (poolInitializing) {
    await new Promise(resolve => setTimeout(resolve, 50))
    return getPool()
  }
  
  poolInitializing = true
  
  try {
    const config = useRuntimeConfig()
    
    const newPool = new Pool({ 
      connectionString: config.databaseUrl,
      max: 10,
      min: 2,
      idleTimeoutMillis: 30000,
      connectionTimeoutMillis: 5000,
      allowExitOnIdle: true
    })
    
    // Error Handler - nur einmal registriert
    newPool.on('error', (err) => {
      console.error('🐘 Unexpected PG pool error:', err.message)
      // Pool bei kritischen Fehlern zurücksetzen
      if (pool === newPool) {
        pool = null
      }
    })
    
    // Verbindung testen
    const client = await newPool.connect()
    client.release()
    
    pool = newPool
    console.log('🐘 PostgreSQL pool initialized')
    
    return pool
  } finally {
    poolInitializing = false
  }
}

// Graceful Shutdown Hook
if (process.env.NODE_ENV === 'production') {
  process.on('SIGTERM', async () => {
    if (pool) {
      console.log('🐘 Closing PostgreSQL pool...')
      await pool.end()
      pool = null
    }
  })
}

export default eventHandler(async (event) => {
  if (event.node.req.method === 'POST') {
    const body = (await readBody(event)) as User
    await publishCustomer({
      name: body.name,
      email: body.email,
      status: body.status,
      location: body.location
    })
    return { success: true, message: 'Customer queued' }
  }

  const dbPool = await getPool()
  const client = await dbPool.connect()
  
  try {
    const { rows } = await client.query(
      'SELECT "id", "name", "email", "createdAt" FROM "User" ORDER BY "createdAt" DESC LIMIT 50'
    )
    return rows as User[]
  } finally {
    client.release()
  }
})
