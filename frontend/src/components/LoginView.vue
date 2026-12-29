<script setup>
import { ref } from 'vue'
import { ShieldCheck, User as UserIcon } from 'lucide-vue-next'

defineProps({
  loading: Boolean,
  error: String,
})
const emit = defineEmits(['login'])

const form = ref({ email: '', password: '' })

function fillDemo(role) {
  form.value =
    role === 'admin'
      ? { email: 'admin@invoku.id', password: 'admin123' }
      : { email: 'staff@invoku.id', password: 'staff123' }
}

function submit() {
  emit('login', { ...form.value })
}
</script>

<template>
  <div class="login-page">
    <div class="login-card">
      <div class="brand-row">
        <div class="logo-mark">IV</div>
        <div>
          <h1 class="brand-title">INVOKU</h1>
          <p class="brand-sub">Electronics & Technology Inventory</p>
        </div>
      </div>
      <form @submit.prevent="submit" class="form-stack">
        <div class="field">
          <label>Email</label>
          <input v-model="form.email" type="email" class="input" required placeholder="admin@invoku.id" />
        </div>
        <div class="field">
          <label>Password</label>
          <input v-model="form.password" type="password" class="input" required placeholder="••••••••" />
        </div>
        <p v-if="error" class="error-banner">{{ error }}</p>
        <button type="submit" class="btn-primary full" :disabled="loading">
          {{ loading ? 'Signing in...' : 'Sign In' }}
        </button>
      </form>
      <div class="demo-bar">
        <span>Demo accounts:</span>
        <div class="demo-btns">
          <button type="button" class="chip-btn" @click="fillDemo('admin')"><ShieldCheck :size="13" /> Admin</button>
          <button type="button" class="chip-btn" @click="fillDemo('staff')"><UserIcon :size="13" /> User</button>
        </div>
      </div>
    </div>
  </div>
</template>