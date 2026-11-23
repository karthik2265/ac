import { Link } from 'react-router-dom'

export function Logo() {
  return (
    <Link
      to="/"
      className="group font-mono font-bold text-xl tracking-tight select-none"
    >
      <span className="text-[var(--accent)] transition-all group-hover:drop-shadow-[0_0_8px_var(--accent)]">
        {'{'}
      </span>
      <span className="text-heading mx-[1px]">ac</span>
      <span className="text-[var(--accent)] transition-all group-hover:drop-shadow-[0_0_8px_var(--accent)]">
        {'}'}
      </span>
    </Link>
  )
}
