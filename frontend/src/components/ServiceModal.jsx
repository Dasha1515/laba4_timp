import { useState } from 'react'

const SERVICES = {
  'passport-basic': {
    name: 'Замена паспорта (плановая)',
    term: 'до 10 рабочих дней',
    price: '1 700 ₽',
  },
  'passport-fast': {
    name: 'Замена паспорта (срочная)',
    term: 'до 3 рабочих дней',
    price: '3 200 ₽',
  },
  registration: {
    name: 'Регистрация по месту жительства',
    term: '1 рабочий день',
    price: '700 ₽',
  },
  'address-ref': {
    name: 'Выдача адресной справки',
    term: 'в день обращения',
    price: '350 ₽',
  },
}

export default function ServiceModal({ open, onClose, onSelect }) {
  const [selected, setSelected] = useState('passport-basic')

  if (!open) return null

  const handleShow = () => {
    onSelect(SERVICES[selected])
    onClose()
  }

  return (
    <div className="modal-overlay" onClick={onClose} role="presentation">
      <div
        className="modal-content"
        role="dialog"
        aria-modal="true"
        aria-labelledby="modalTitle"
        onClick={(e) => e.stopPropagation()}
      >
        <div className="modal-head">
          <h2 id="modalTitle">Список услуг</h2>
          <button className="btn btn-light" type="button" onClick={onClose}>
            Закрыть
          </button>
        </div>
        <label htmlFor="serviceSelect">Выберите услугу</label>
        <select
          id="serviceSelect"
          className="service-select"
          value={selected}
          onChange={(e) => setSelected(e.target.value)}
        >
          {Object.entries(SERVICES).map(([key, s]) => (
            <option key={key} value={key}>
              {s.name}
            </option>
          ))}
        </select>
        <div className="modal-actions">
          <button className="btn" type="button" onClick={handleShow}>
            Показать
          </button>
        </div>
      </div>
    </div>
  )
}
