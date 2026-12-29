<script setup>
import { ref } from 'vue'
import {
  Eye,
  EyeOff,
  ArrowRight,
  Boxes,
  ShieldCheck,
  BarChart3,
  CheckCircle2,
  Sun,
  Moon,
} from 'lucide-vue-next'

defineProps({
  loading: Boolean,
  error: String,
  success: String,
  theme: {
    type: String,
    default: 'dark',
  },
})
const emit = defineEmits(['login', 'register', 'toggle-theme'])

const mode = ref('login') // 'login' | 'register'
const showPassword = ref(false)
const showConfirm = ref(false)
const localError = ref('')

const loginForm = ref({ email: '', password: '' })
const registerForm = ref({
  username: '',
  email: '',
  password: '',
  confirmPassword: '',
})

function switchMode(m) {
  mode.value = m
  localError.value = ''
}

function submitLogin() {
  localError.value = ''
  emit('login', { ...loginForm.value })
}

function submitRegister() {
  localError.value = ''
  if (!registerForm.value.username.trim()) {
    localError.value = 'Username is required.'
    return
  }
  if (registerForm.value.password.length < 6) {
    localError.value = 'Password must be at least 6 characters.'
    return
  }
  if (registerForm.value.password !== registerForm.value.confirmPassword) {
    localError.value = 'Password and confirmation do not match.'
    return
  }
  emit('register', {
    username: registerForm.value.username.trim(),
    email: registerForm.value.email.trim(),
    password: registerForm.value.password,
  })
}
</script>

<template>
  <div class="auth-shell">
    <!-- Floating Theme Toggle -->
    <button
      type="button"
      class="auth-theme-btn"
      @click="emit('toggle-theme')"
      :title="theme === 'dark' ? 'Switch to Light Mode' : 'Switch to Dark Mode'"
    >
      <Sun v-if="theme === 'dark'" :size="16" />
      <Moon v-else :size="16" />
    </button>

    <!-- Left Branding Panel -->
    <div class="auth-visual">
      <div class="auth-visual-glow"></div>
      <div class="auth-visual-content">
        <div class="brand-row">
          <div class="logo-mark lg">IV</div>
          <div>
            <h1 class="brand-title">INVOKU</h1>
            <p class="brand-sub">Electronics & Technology Inventory</p>
          </div>
        </div>

        <h2 class="auth-headline">
          Control stock, requests, and movements in <span>one workspace</span>.
        </h2>
        <p class="auth-desc">
          Track real-time inventory levels, process user product requests with approval workflows, and export clean reports from actual database records.
        </p>

        <div class="auth-features">
          <div class="auth-feature-item">
            <div class="auth-feature-icon"><Boxes :size="16" /></div>
            <div>
              <strong>Real-time Stock Tracking</strong>
              <span>Automatic stock-in & stock-out synchronization</span>
            </div>
          </div>
          <div class="auth-feature-item">
            <div class="auth-feature-icon"><ShieldCheck :size="16" /></div>
            <div>
              <strong>Role-Based Approval Flow</strong>
              <span>Separate workspaces for Admin & User accounts</span>
            </div>
          </div>
          <div class="auth-feature-item">
            <div class="auth-feature-icon"><BarChart3 :size="16" /></div>
            <div>
              <strong>Live Analytics & Reports</strong>
              <span>Movement trends and instant CSV exports</span>
            </div>
          </div>
        </div>
      </div>

      <div class="auth-visual-footer">
        <CheckCircle2 :size="14" />
        <span>Connected to FastAPI & PostgreSQL</span>
      </div>
    </div>

    <!-- Right Form Panel -->
    <div class="auth-form-side">
      <div class="auth-card">
        <div class="auth-tabs">
          <button
            type="button"
            class="auth-tab"
            :class="{ active: mode === 'login' }"
            @click="switchMode('login')"
          >
            Sign In
          </button>
          <button
            type="button"
            class="auth-tab"
            :class="{ active: mode === 'register' }"
            @click="switchMode('register')"
          >
            Create Account
          </button>
        </div>

        <div class="auth-card-head">
          <h3>{{ mode === 'login' ? 'Welcome back' : 'Create your account' }}</h3>
          <p>
            {{
              mode === 'login'
                ? 'Sign in with your INVOKU credentials to continue.'
                : 'Register a new user account to browse catalog and request products.'
            }}
          </p>
        </div>

        <!-- SIGN IN FORM -->
        <form v-if="mode === 'login'" @submit.prevent="submitLogin" class="form-stack">
          <div class="field">
            <label>Email Address</label>
            <input
              v-model="loginForm.email"
              type="email"
              class="input"
              required
              placeholder="name@company.com"
            />
          </div>
          <div class="field">
            <label>Password</label>
            <div class="password-wrap">
              <input
                v-model="loginForm.password"
                :type="showPassword ? 'text' : 'password'"
                class="input"
                required
                placeholder="Enter your password"
              />
              <button type="button" class="password-toggle" @click="showPassword = !showPassword">
                <EyeOff v-if="showPassword" :size="15" />
                <Eye v-else :size="15" />
              </button>
            </div>
          </div>

          <p v-if="success" class="auth-success">{{ success }}</p>
          <p v-if="localError || error" class="error-banner">{{ localError || error }}</p>

          <button type="submit" class="btn-primary full auth-submit" :disabled="loading">
            <span>{{ loading ? 'Signing in...' : 'Sign In' }}</span>
            <ArrowRight v-if="!loading" :size="16" />
          </button>
        </form>

        <!-- REGISTER FORM -->
        <form v-else @submit.prevent="submitRegister" class="form-stack">
          <div class="field">
            <label>Username</label>
            <input
              v-model="registerForm.username"
              type="text"
              class="input"
              required
              placeholder="e.g. bima_pratama"
            />
          </div>
          <div class="field">
            <label>Email Address</label>
            <input
              v-model="registerForm.email"
              type="email"
              class="input"
              required
              placeholder="name@company.com"
            />
          </div>
          <div class="field">
            <label>Password</label>
            <div class="password-wrap">
              <input
                v-model="registerForm.password"
                :type="showPassword ? 'text' : 'password'"
                class="input"
                required
                placeholder="Min. 6 characters"
              />
              <button type="button" class="password-toggle" @click="showPassword = !showPassword">
                <EyeOff v-if="showPassword" :size="15" />
                <Eye v-else :size="15" />
              </button>
            </div>
          </div>
          <div class="field">
            <label>Confirm Password</label>
            <div class="password-wrap">
              <input
                v-model="registerForm.confirmPassword"
                :type="showConfirm ? 'text' : 'password'"
                class="input"
                required
                placeholder="Repeat your password"
              />
              <button type="button" class="password-toggle" @click="showConfirm = !showConfirm">
                <EyeOff v-if="showConfirm" :size="15" />
                <Eye v-else :size="15" />
              </button>
            </div>
          </div>

          <p v-if="localError || error" class="error-banner">{{ localError || error }}</p>

          <button type="submit" class="btn-primary full auth-submit" :disabled="loading">
            <span>{{ loading ? 'Creating account...' : 'Create Account' }}</span>
            <ArrowRight v-if="!loading" :size="16" />
          </button>
        </form>

        <p class="auth-switch-hint">
          <template v-if="mode === 'login'">
            Don't have an account?
            <button type="button" class="link-btn" @click="switchMode('register')">Register here</button>
          </template>
          <template v-else>
            Already have an account?
            <button type="button" class="link-btn" @click="switchMode('login')">Sign in</button>
          </template>
        </p>
      </div>
    </div>
  </div>
</template>