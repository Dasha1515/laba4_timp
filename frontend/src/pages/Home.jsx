import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { api } from '../api/client'
import ServiceModal from '../components/ServiceModal'
import { STATUS_LABELS } from '../constants/labels'
export default function Home() {
  const [modalOpen, setModalOpen] = useState(false)
  const [serviceResult, setServiceResult] = useState(null)
  const [overview, setOverview] = useState(null)

  useEffect(() => {
    api.get('/stats/overview').then(({ data }) => setOverview(data)).catch(() => {})
  }, [])

  return (
    <>
      <section className="card">
        <h1>Безопасность в сфере электронных услуг и сервисов</h1>
        <p>
          Портал предназначен для безопасной подачи заявлений гражданами: замена паспорта,
          регистрация по месту жительства, получение справок и других социально значимых
          документов.
        </p>
        <div className="actions">
          <Link className="btn" to="/dashboard">
            Реестр обращений
          </Link>
          <Link className="btn btn-light" to="/dashboard?mine=1">
            Мои обращения
          </Link>
          <Link className="btn btn-light" to="/posts/new">
            Подать обращение
          </Link>
        </div>
      </section>

      {overview && overview.posts_total > 0 && (
        <section className="card">
          <h2>Статистика портала</h2>
          <div className="stats-grid stats-grid-compact">
            <div className="stat-box">
              <span className="stat-num">{overview.users_total}</span>
              <span className="stat-label">Пользователей</span>
            </div>
            <div className="stat-box">
              <span className="stat-num">{overview.posts_total}</span>
              <span className="stat-label">Обращений</span>
            </div>
            <div className="stat-box">
              <span className="stat-num">{overview.documents_total}</span>
              <span className="stat-label">Документов</span>
            </div>
          </div>
          <ul className="status-summary">
            {Object.entries(overview.posts_by_status).map(([key, val]) => (
              <li key={key}>
                {STATUS_LABELS[key] || key}: <strong>{val}</strong>
              </li>
            ))}
          </ul>
        </section>
      )}

      <section className="card">
        <h2>Подача заявлений</h2>
        <ul>
          <li>
            <strong>Смена паспорта</strong> (по возрасту, при утрате, при смене фамилии).
          </li>
          <li>
            <strong>Регистрация / снятие с регистрации</strong> по месту жительства.
          </li>
          <li>
            <strong>Выдача архивных и адресных справок</strong> в электронном виде.
          </li>
          <li>
            <strong>Запись на приём</strong> в территориальные центры обслуживания.
          </li>
        </ul>
      </section>

      <section className="card">
        <h2>Расценки на услуги</h2>
        <p>Выберите услугу из списка и нажмите кнопку, чтобы посмотреть срок выполнения и стоимость.</p>
        <ul className="service-list">
          <li>Замена паспорта (плановая)</li>
          <li>Замена паспорта (срочная)</li>
          <li>Регистрация по месту жительства</li>
          <li>Выдача адресной справки</li>
        </ul>
        <button className="btn" type="button" onClick={() => setModalOpen(true)}>
          Выбрать услугу
        </button>
        <div className="result">
          {serviceResult ? (
            <>
              <p>
                <strong>Услуга:</strong> {serviceResult.name}
              </p>
              <p>
                <strong>Срок выполнения:</strong> {serviceResult.term}
              </p>
              <p>
                <strong>Цена:</strong> {serviceResult.price}
              </p>
            </>
          ) : (
            <>
              <p>
                <strong>Услуга:</strong> не выбрана
              </p>
              <p>
                <strong>Срок выполнения:</strong> —
              </p>
              <p>
                <strong>Цена:</strong> —
              </p>
            </>
          )}
        </div>
        <footer className="site-footer">
          Тарифы и сроки указаны в соответствии с внутренним регламентом предоставления услуг.
        </footer>
      </section>

      <ServiceModal
        open={modalOpen}
        onClose={() => setModalOpen(false)}
        onSelect={setServiceResult}
      />
    </>
  )
}
