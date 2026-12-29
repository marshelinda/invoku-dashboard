<script setup>
import { ref, watch } from 'vue'
import { X, Eye, EyeOff, LogOut } from 'lucide-vue-next'
import api from '../services/api'

const props = defineProps({
  show: Boolean,
  user: Object,
  isAdmin: Boolean,
})
const emit = defineEmits(['close', 'save-profile', 'request-logout', 'toast'])

const profileForm = ref({ username: '', email: '' })
const passwordForm = ref({ current: '', next: '', confirm: '' })
const showPass = ref({ current: false, next: false, confirm: false })
const passFeedback = ref({ msg: '', type: '' })
const savingPassword = ref(false)

watch(
  () => props.show,
  (val) => {
    if (val) {
      profileForm.value = { username: props.user?.username || '', email: props.user?.email || '' }
      passwordForm.value = { current: '', next: '', confirm: '' }
      passFeedback.value = { msg: '', type: '' }
    }
  }
)

function saveProfile() {
  if (!profileForm.value.username.trim() || !profileForm.value.email.trim()) {
    emit('toast', 'Username and email cannot be empty.', 'error')
    return
  }
  emit('save-profile', {
    username: profileForm.value.username.trim(),
    email: profileForm.value.email.trim(),
  })
}

async function savePassword() {
  passFeedback.value = { msg: '', type: '' }
  if (!passwordForm.value.current || !passwordForm.value.next) {
    passFeedback.value = { msg: 'All password fields are required.', type: 'error' }
    return
  }
  if (passwordForm.value.next.length < 6) {
    passFeedback.value = { msg: 'New password must be at least 6 characters.', type: 'error' }
    return
  }
  if (passwordForm.value.next !== passwordForm.value.confirm) {
    passFeedback.value = { msg: 'New password and confirmation do not match.', type: 'error' }
    return
  }

  savingPassword.value = true
  try {
    await api.put('/api/auth/password', {
      current_password: passwordForm.value.current,
      new_password: passwordForm.value.next,
    })
    passwordForm.value = { current: '', next: '', confirm: '' }
    passFeedback.value = { msg: 'Password updated successfully.', type: 'success' }
    emit('toast', 'Password updated successfully.', 'success')
  } catch (err) {
    const msg = err.response?.data?.detail || 'Failed to update password.'
    passFeedback.value = { msg, type: 'error' }
    emit('toast', msg, 'error')
  } finally {
    savingPassword.value = false
  }
}
</script>

<template>
  <div v-if="show" class="modal-backdrop" @click.self="emit('close')">
    <div class="profile-single-modal">
      <div class="modal-head" style="margin-bottom:0">
        <h3>Profile & Account</h3>
        <button class="icon-btn" @click="emit('close')"><X :size="15" /></button>
      </div>
      <div class="profile-single-head">
        <div class="avatar lg">{{ user?.username?.slice(0, 2).toUpperCase() }}</div>
        <div>
          <strong style="font-size:15px">{{ user?.username }}</strong>
          <p class="brand-sub" style="margin:2px 0">{{ user?.email }}</p>
          <span class="badge info">{{ isAdmin ? 'ADMIN' : 'USER' }}</span>
        </div>
      </div>
      <form @submit.prevent="saveProfile" class="profile-single-section">
        <h4>Edit Profile</h4>
        <div class="form-row">
          <div class="field"><label>Username</label><input v-model="profileForm.username" class="input" required /></div>
          <div class="field"><label>Email</label><input v-model="profileForm.email" type="email" class="input" required /></div>
        </div>
        <div class="modal-actions" style="margin-top:4px"><button type="submit" class="btn-secondary">Save Profile</button></div>
      </form>
      <form @submit.prevent="savePassword" class="profile-single-section">
        <h4>Security & Password</h4>
        <div class="field">
          <label>Current Password</label>
          <div class="password-wrap">
            <input v-model="passwordForm.current" :type="showPass.current ? 'text' : 'password'" class="input" required />
            <button type="button" class="password-toggle" @click="showPass.current = !showPass.current">
              <EyeOff v-if="showPass.current" :size="15" /><Eye v-else :size="15" />
            </button>
          </div>
        </div>
        <div class="form-row">
          <div class="field">
            <label>New Password</label>
            <div class="password-wrap">
              <input v-model="passwordForm.next" :type="showPass.next ? 'text' : 'password'" class="input" required />
              <button type="button" class="password-toggle" @click="showPass.next = !showPass.next">
                <EyeOff v-if="showPass.next" :size="15" /><Eye v-else :size="15" />
              </button>
            </div>
          </div>
          <div class="field">
            <label>Confirm Password</label>
            <div class="password-wrap">
              <input v-model="passwordForm.confirm" :type="showPass.confirm ? 'text' : 'password'" class="input" required />
              <button type="button" class="password-toggle" @click="showPass.confirm = !showPass.confirm">
                <EyeOff v-if="showPass.confirm" :size="15" /><Eye v-else :size="15" />
              </button>
            </div>
          </div>
        </div>
        <p v-if="passFeedback.msg" :style="{ color: passFeedback.type === 'error' ? 'var(--danger)' : 'var(--accent-primary)', margin: 0, fontSize: '12px' }">
          {{ passFeedback.msg }}
        </p>
        <div class="modal-actions" style="margin-top:4px">
          <button type="submit" class="btn-primary" :disabled="savingPassword">
            {{ savingPassword ? 'Updating...' : 'Update Password' }}
          </button>
        </div>
      </form>
      <div style="display:flex; justify-content:space-between; align-items:center">
        <span class="text-muted" style="font-size:12px">End current session safely</span>
        <button type="button" class="btn-danger" @click="emit('request-logout')"><LogOut :size="14" /> Logout</button>
      </div>
    </div>
  </div>
</template>