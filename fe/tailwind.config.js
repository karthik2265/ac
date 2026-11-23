/** @type {import('tailwindcss').Config} */
export default {
  darkMode: 'class',
  content: ['./index.html', './src/**/*.{ts,tsx}'],
  theme: {
    extend: {
      fontFamily: {
        sans: ['Inter', 'Helvetica', 'Arial', 'sans-serif'],
        mono: ['"JetBrains Mono"', '"Courier New"', 'monospace'],
      },
      fontSize: {
        code: ['0.8125rem', { lineHeight: '1.6' }],
      },
      colors: {
        brand: {
          950: '#0F172A',
          900: '#161B22',
          800: '#1E293B',
          700: '#334155',
          600: '#475569',
          400: '#94A3B8',
          300: '#CBD5E1',
          200: '#E2E8F0',
          100: '#F1F5F9',
          50:  '#F8FAFC',
        },
        accent: {
          DEFAULT: '#388BFD',
          light:   '#4FC1FF',
        },
        syntax: {
          comment:  '#6A9955',
          symbol:   '#4FC1FF',
          keyword:  '#DCDC64',
          string:   '#CE9178',
          number:   '#B5CEA8',
          operator: '#B4B4B4',
          default:  '#C8C8C8',
        },
        note: {
          bg:            '#FEF3C7',
          border:        '#EAB308',
          text:          '#785000',
          'dark-bg':     '#422006',
          'dark-border': '#D97706',
          'dark-text':   '#FDE68A',
        },
        match: {
          bg:          '#BBF7D0',
          text:        '#14532D',
          label:       '#15803D',
          'dark-bg':   '#14532D',
          'dark-text': '#BBF7D0',
        },
      },
      // Semantic aliases backed by CSS vars — use these in components
      backgroundColor: {
        page:    'var(--bg-page)',
        surface: 'var(--bg-surface)',
        section: 'var(--bg-section)',
        code:    'var(--bg-code)',
      },
      textColor: {
        primary: 'var(--text-primary)',
        heading: 'var(--text-heading)',
        muted:   'var(--text-muted)',
        footer:  'var(--text-footer)',
      },
      borderColor: {
        divider: 'var(--border-divider)',
        code:    'var(--border-code)',
      },
    },
  },
  plugins: [],
}
