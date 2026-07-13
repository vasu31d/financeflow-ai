import { useState, type FormEvent } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { motion } from 'framer-motion'
import { Mail, Lock, ArrowRight, AlertCircle } from 'lucide-react'
import { Button } from '@/components/ui/Button'
import { Input, Label } from '@/components/ui/Input'
import { CardStrong } from '@/components/ui/Card'
import { useAuth } from '@/context/AuthContext'

export function LoginPage() {
  const { login } = useAuth()
  const navigate = useNavigate()
  const [email, setEmail] = useState('aditi@flowlabs.io')
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')
  const [isSubmitting, setIsSubmitting] = useState(false)

  async function handleSubmit(e: FormEvent) {
    e.preventDefault()
    setError('')
    setIsSubmitting(true)
    try {
      await login({ email, password: password || 'demo' })
      navigate('/app/dashboard')
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Something went wrong. Try again.')
    } finally {
      setIsSubmitting(false)
    }
  }

  return (
    <div className="min-h-screen bg-ambient flex items-center justify-center px-4">
      <motion.div initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.4 }} className="w-full max-w-md">
        <Link to="/" className="flex items-center justify-center gap-2.5 mb-8">
          <svg width="28" height="28" viewBox="0 0 32 32" fill="none">
            <rect width="32" height="32" rx="8" fill="#0F1420" />
            <path d="M5 20 Q10 10 16 16 T27 11" stroke="#2DD4BF" strokeWidth="2.4" strokeLinecap="round" fill="none" />
          </svg>
          <span className="font-display font-semibold text-mist-100 text-lg">FinanceFlow</span>
        </Link>

        <CardStrong className="p-8">
          <h1 className="font-display text-xl font-semibold text-mist-100 mb-1">Welcome back</h1>
          <p className="text-sm text-mist-400 mb-6">Log in to your FinanceFlow AI workspace.</p>

          {error && (
            <div className="flex items-center gap-2 rounded-lg bg-ember-500/10 border border-ember-500/25 px-3 py-2.5 text-sm text-ember-400 mb-4">
              <AlertCircle size={15} /> {error}
            </div>
          )}

          <form onSubmit={handleSubmit} className="space-y-4">
            <div>
              <Label htmlFor="email">Email</Label>
              <div className="relative">
                <Mail size={15} className="absolute left-3.5 top-1/2 -translate-y-1/2 text-mist-400" />
                <Input id="email" type="email" value={email} onChange={(e) => setEmail(e.target.value)} className="pl-9" placeholder="you@company.com" required />
              </div>
            </div>
            <div>
              <Label htmlFor="password">Password</Label>
              <div className="relative">
                <Lock size={15} className="absolute left-3.5 top-1/2 -translate-y-1/2 text-mist-400" />
                <Input id="password" type="password" value={password} onChange={(e) => setPassword(e.target.value)} className="pl-9" placeholder="Any password works in this demo" />
              </div>
            </div>
            <Button type="submit" className="w-full" disabled={isSubmitting}>
              {isSubmitting ? 'Signing in…' : 'Log in'} <ArrowRight size={16} />
            </Button>
          </form>

          <button
            onClick={() => {
              setEmail('aditi@flowlabs.io')
              setPassword('demo')
            }}
            className="w-full mt-3 text-xs text-mist-400 hover:text-flow-300 transition-colors"
          >
            Use demo credentials
          </button>
        </CardStrong>

        <p className="text-center text-sm text-mist-400 mt-6">
          Don't have an account?{' '}
          <Link to="/register" className="text-flow-300 font-medium hover:text-flow-200">
            Create one
          </Link>
        </p>
      </motion.div>
    </div>
  )
}
