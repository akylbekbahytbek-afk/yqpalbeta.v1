export const LANGUAGE_STORAGE_KEY = 'yqpalai_lang'

export const DEFAULT_LANGUAGE = 'ru'
export const FALLBACK_LANGUAGE = 'ru'

export const SUPPORTED_LANGUAGES = ['ru', 'en', 'kk']

const LANGUAGE_ALIASES = {
  kz: 'kk',
}

export const normalizeLanguage = (value) => {
  const normalized = String(value || '')
    .trim()
    .toLowerCase()

  const resolved = LANGUAGE_ALIASES[normalized] || normalized
  return SUPPORTED_LANGUAGES.includes(resolved) ? resolved : DEFAULT_LANGUAGE
}

export const getStoredLanguage = () => {
  if (typeof window === 'undefined') {
    return DEFAULT_LANGUAGE
  }

  return normalizeLanguage(window.localStorage.getItem(LANGUAGE_STORAGE_KEY))
}
