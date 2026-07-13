import { Link } from 'react-router-dom'
import { Button } from '@/components/ui/Button'

export function NotFoundPage() {
  return (
    <div className="min-h-screen bg-ambient flex flex-col items-center justify-center text-center px-4">
      <span className="font-display text-6xl font-semibold text-mist-100 mb-2">404</span>
      <p className="text-mist-400 mb-6">That page doesn't exist, or has moved.</p>
      <Link to="/">
        <Button variant="secondary">Back to home</Button>
      </Link>
    </div>
  )
}
