export const STATUS_LABELS = {
  new: 'Новое',
  in_progress: 'В работе',
  done: 'Выполнено',
}

export const SERVICE_LABELS = {
  passport: 'Паспорт',
  'passport-fast': 'Паспорт (срочно)',
  registration: 'Регистрация',
  certificate: 'Справка',
  appointment: 'Запись на приём',
}

export const DOC_TYPE_LABELS = {
  passport_scan: 'Скан паспорта',
  application_form: 'Заявление',
  registration_doc: 'Документ о регистрации',
  photo: 'Фотография',
  other: 'Иной документ',
}

export const DOC_STATUS_LABELS = {
  pending: 'На проверке',
  verified: 'Принят',
  rejected: 'Отклонён',
}

export const STATUS_OPTIONS = Object.entries(STATUS_LABELS).map(([value, label]) => ({
  value,
  label,
}))

export const SERVICE_OPTIONS = Object.entries(SERVICE_LABELS).map(([value, label]) => ({
  value,
  label,
}))

export const DOC_TYPE_OPTIONS = Object.entries(DOC_TYPE_LABELS).map(([value, label]) => ({
  value,
  label,
}))
