import { useState } from 'react'
import { CreditCard, Check } from 'lucide-react'
import { PageHeader } from '@/components/shared/PageHeader'
import { Tabs } from '@/components/ui/Tabs'
import { Card } from '@/components/ui/Card'
import { Avatar } from '@/components/ui/Card'
import { Button } from '@/components/ui/Button'
import { Input, Label } from '@/components/ui/Input'
import { useAuth } from '@/context/AuthContext'

type Tab = 'profile' | 'notifications' | 'security' | 'billing'

function Toggle({ label, description, defaultChecked = true }: { label: string; description: string; defaultChecked?: boolean }) {
  const [checked, setChecked] = useState(defaultChecked)
  return (
    <div className="flex items-center justify-between py-3 border-b border-white/[0.06] last:border-0">
      <div>
        <div className="text-sm font-medium text-mist-100">{label}</div>
        <div className="text-xs text-mist-400 mt-0.5">{description}</div>
      </div>
      <button
        onClick={() => setChecked((v) => !v)}
        className={`w-10 h-6 rounded-full transition-colors relative shrink-0 ${checked ? 'bg-flow-500' : 'bg-white/[0.12]'}`}
      >
        <span className={`absolute top-0.5 h-5 w-5 rounded-full bg-white transition-transform ${checked ? 'translate-x-4' : 'translate-x-0.5'}`} />
      </button>
    </div>
  )
}

export function SettingsPage() {
  const { user } = useAuth()
  const [tab, setTab] = useState<Tab>('profile')
  const [name, setName] = useState(user?.name || '')
  const [email, setEmail] = useState(user?.email || '')
  const [saved, setSaved] = useState(false)

  function handleSave() {
    setSaved(true)
    setTimeout(() => setSaved(false), 2000)
  }

  return (
    <div>
      <PageHeader
        title="Settings"
        description="Manage your profile, notifications, and account security."
        actions={
          <Tabs
            tabs={[
              { value: 'profile', label: 'Profile' },
              { value: 'notifications', label: 'Notifications' },
              { value: 'security', label: 'Security' },
              { value: 'billing', label: 'Billing' },
            ]}
            active={tab}
            onChange={setTab}
          />
        }
      />

      {tab === 'profile' && (
        <Card className="max-w-xl">
          <div className="flex items-center gap-4 mb-6">
            <Avatar name={user?.name || 'User'} size={56} />
            <div>
              <Button size="sm" variant="secondary">Change photo</Button>
            </div>
          </div>
          <div className="space-y-4">
            <div>
              <Label htmlFor="name">Full name</Label>
              <Input id="name" value={name} onChange={(e) => setName(e.target.value)} />
            </div>
            <div>
              <Label htmlFor="email">Email</Label>
              <Input id="email" type="email" value={email} onChange={(e) => setEmail(e.target.value)} />
            </div>
            <Button onClick={handleSave}>
              {saved ? <><Check size={15} /> Saved</> : 'Save changes'}
            </Button>
          </div>
        </Card>
      )}

      {tab === 'notifications' && (
        <Card className="max-w-xl">
          <Toggle label="Overdue invoice alerts" description="Get notified when an invoice becomes overdue." />
          <Toggle label="Budget alerts" description="Notify me when a category exceeds its budget." />
          <Toggle label="Weekly summary" description="A digest of spending, sent every Monday." defaultChecked={false} />
          <Toggle label="AI insight alerts" description="Notify me about anomalies and duplicate detections." />
        </Card>
      )}

      {tab === 'security' && (
        <Card className="max-w-xl">
          <div className="space-y-4">
            <div>
              <Label htmlFor="current">Current password</Label>
              <Input id="current" type="password" />
            </div>
            <div>
              <Label htmlFor="new">New password</Label>
              <Input id="new" type="password" />
            </div>
            <Button>Update password</Button>
          </div>
          <div className="mt-6 pt-6 border-t border-white/[0.06]">
            <Toggle label="Two-factor authentication" description="Add an extra layer of security to your account." defaultChecked={false} />
          </div>
        </Card>
      )}

      {tab === 'billing' && (
        <Card className="max-w-xl">
          <div className="flex items-center justify-between mb-4">
            <div>
              <div className="text-sm font-medium text-mist-100">Current plan</div>
              <div className="text-xs text-mist-400 mt-0.5">Pro — unlimited invoices & AI insights</div>
            </div>
            <span className="rounded-full bg-flow-500/15 text-flow-300 border border-flow-500/25 px-3 py-1 text-xs font-medium">Active</span>
          </div>
          <div className="flex items-center gap-3 rounded-lg bg-white/[0.04] border border-white/[0.07] px-3.5 py-3 mb-4">
            <CreditCard size={16} className="text-mist-400" />
            <span className="text-sm text-mist-200">Visa •••• 4821</span>
          </div>
          <Button variant="secondary">Manage billing</Button>
        </Card>
      )}
    </div>
  )
}
