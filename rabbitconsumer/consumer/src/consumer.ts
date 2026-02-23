import amqp from 'amqplib'
import { PrismaClient } from '@prisma/client'

const prisma = new PrismaClient()

async function start() {
  const rabbitUrl = `amqp://${process.env.RABBITMQ_USER}:${process.env.RABBITMQ_PASS}@${process.env.RABBITMQ_HOST}:5672`
  const conn = await amqp.connect(rabbitUrl)

  const ch = await conn.createChannel()
  const queue = 'customers'
  await ch.assertQueue(queue, { durable: true })

  ch.consume(queue, async (msg) => {
    if (!msg) return
    const data = JSON.parse(msg.content.toString())
    console.log('Received new customer:', data)

    try{
      await prisma.user.create({ data })
      ch.ack(msg)
    } catch(e) {
      console.error(e)
    }
  })
}

start().catch(console.error)