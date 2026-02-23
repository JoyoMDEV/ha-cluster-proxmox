// https://nuxt.com/docs/api/configuration/nuxt-config
export default defineNuxtConfig({
  modules: [
    '@nuxt/eslint',
    '@nuxt/ui',
    '@vueuse/nuxt'
  ],

  devtools: {
    enabled: true
  },

  css: ['~/assets/css/main.css'],
  runtimeConfig: {
    databaseUrl: process.env.DATABASE_URL || 'postgresql://admin:{{ vault_default_password }}@192.168.110.21:5432/appdb',
    rabbitmqHost: process.env.RABBITMQ_HOST || '192.168.110.21',
    rabbitmqUser: process.env.RABBITMQ_USER || 'user',
    rabbitmqPass: process.env.RABBITMQ_PASS || '{{ vault_default_password }}',
    rabbitmqPort: process.env.RABBITMQ_PORT || '5672',
    rabbitmqQueue: process.env.RABBITMQ_QUEUE || 'customers'
  },

  routeRules: {
    '/api/**': {
      cors: true
    }
  },
  compatibilityDate: '2024-07-11',

  eslint: {
    config: {
      stylistic: {
        commaDangle: 'never',
        braceStyle: '1tbs'
      }
    }
  }
})
