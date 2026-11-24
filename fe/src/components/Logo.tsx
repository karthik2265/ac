import { Link } from 'react-router-dom'
import logoSvg from '@/assets/logo.svg'

export function Logo() {
  return (
    <Link to="/" className="select-none">
      <img src={logoSvg} alt="{ac}" className="h-9 w-9 rounded-md" />
    </Link>
  )
}
