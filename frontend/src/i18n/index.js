import i18n from 'i18next'
import { initReactI18next } from 'react-i18next'
import enAdmin from '../locales/en/admin.json'
import enAuth from '../locales/en/auth.json'
import enCommon from '../locales/en/common.json'
import enDashboard from '../locales/en/dashboard.json'
import enDoctors from '../locales/en/doctors.json'
import enErrors from '../locales/en/errors.json'
import enForms from '../locales/en/forms.json'
import enLayout from '../locales/en/layout.json'
import enPatients from '../locales/en/patients.json'
import enPredictions from '../locales/en/predictions.json'
import enTables from '../locales/en/tables.json'
import kkAdmin from '../locales/kk/admin.json'
import kkAuth from '../locales/kk/auth.json'
import kkCommon from '../locales/kk/common.json'
import kkDashboard from '../locales/kk/dashboard.json'
import kkDoctors from '../locales/kk/doctors.json'
import kkErrors from '../locales/kk/errors.json'
import kkForms from '../locales/kk/forms.json'
import kkLayout from '../locales/kk/layout.json'
import kkPatients from '../locales/kk/patients.json'
import kkPredictions from '../locales/kk/predictions.json'
import kkTables from '../locales/kk/tables.json'
import ruAdmin from '../locales/ru/admin.json'
import ruAuth from '../locales/ru/auth.json'
import ruCommon from '../locales/ru/common.json'
import ruDashboard from '../locales/ru/dashboard.json'
import ruDoctors from '../locales/ru/doctors.json'
import ruErrors from '../locales/ru/errors.json'
import ruForms from '../locales/ru/forms.json'
import ruLayout from '../locales/ru/layout.json'
import ruPatients from '../locales/ru/patients.json'
import ruPredictions from '../locales/ru/predictions.json'
import ruTables from '../locales/ru/tables.json'
import {
  DEFAULT_LANGUAGE,
  FALLBACK_LANGUAGE,
  LANGUAGE_STORAGE_KEY,
  SUPPORTED_LANGUAGES,
  getStoredLanguage,
  normalizeLanguage,
} from './locales'

const resources = {
  ru: {
    admin: ruAdmin,
    auth: ruAuth,
    common: ruCommon,
    dashboard: ruDashboard,
    doctors: ruDoctors,
    errors: ruErrors,
    forms: ruForms,
    layout: ruLayout,
    patients: ruPatients,
    predictions: ruPredictions,
    tables: ruTables,
  },
  en: {
    admin: enAdmin,
    auth: enAuth,
    common: enCommon,
    dashboard: enDashboard,
    doctors: enDoctors,
    errors: enErrors,
    forms: enForms,
    layout: enLayout,
    patients: enPatients,
    predictions: enPredictions,
    tables: enTables,
  },
  kk: {
    admin: kkAdmin,
    auth: kkAuth,
    common: kkCommon,
    dashboard: kkDashboard,
    doctors: kkDoctors,
    errors: kkErrors,
    forms: kkForms,
    layout: kkLayout,
    patients: kkPatients,
    predictions: kkPredictions,
    tables: kkTables,
  },
}

const applyLanguageSideEffects = (language) => {
  if (typeof document !== 'undefined') {
    document.documentElement.lang = language
  }

  if (typeof window !== 'undefined') {
    window.localStorage.setItem(LANGUAGE_STORAGE_KEY, language)
  }
}

const initialLanguage = getStoredLanguage()

i18n
  .use(initReactI18next)
  .init({
    resources,
    lng: initialLanguage,
    fallbackLng: FALLBACK_LANGUAGE,
    supportedLngs: SUPPORTED_LANGUAGES,
    defaultNS: 'common',
    fallbackNS: 'common',
    ns: ['common', 'layout', 'errors', 'tables', 'forms', 'auth', 'dashboard', 'doctors', 'patients', 'predictions', 'admin'],
    interpolation: {
      escapeValue: false,
    },
  })

applyLanguageSideEffects(initialLanguage)

i18n.on('languageChanged', (language) => {
  applyLanguageSideEffects(normalizeLanguage(language))
})

if (i18n.language !== DEFAULT_LANGUAGE) {
  const normalizedLanguage = normalizeLanguage(i18n.language)
  if (normalizedLanguage !== i18n.language) {
    void i18n.changeLanguage(normalizedLanguage)
  }
}

export default i18n
