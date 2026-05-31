import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { api, getErrorMessage } from '../api/client'
import { useAuth } from '../context/AuthContext'
import { useToast } from '../context/ToastContext'

export default function Profile() {
  const { user } = useAuth()
  const { showToast } = useToast()
  const [stats, setStats] = useState(null)

  useEffect(() => {
    api
      .get('/stats/me')
      .then(({ data }) => setStats(data))
      .catch((err) => showToast(getErrorMessage(err), 'error'))
  }, [showToast])

  return (
    <>
      <section className="card">
        <h1>Личный кабинет</h1>
        <dl className="profile-dl">
          <dt>ID</dt>
          <dd>{user?.id}</dd>
          <dt>Имя пользователя</dt>
          <dd>{user?.username}</dd>
          <dt>Email</dt>
          <dd>{user?.email}</dd>
          <dt>Дата регистрации</dt>
          <dd>{user?.created_at ? new Date(user.created_at).toLocaleString() : '—'}</dd>
        </dl>
      </section>

      {stats && (
        <section className="card">
          <h2>Статистика обращений</h2>
          <div className="stats-grid">
            <div className="stat-box">
              <span className="stat-num">{stats.posts_total}</span>
              <span className="stat-label">Всего обращений</span>
            </div>
            <div className="stat-box">
              <span className="stat-num">{stats.posts_new}</span>
              <span className="stat-label">Новые</span>
            </div>
            <div className="stat-box">
              <span className="stat-num">{stats.posts_in_progress}</span>
              <span className="stat-label">В работе</span>
            </div>
            <div className="stat-box">
              <span className="stat-num">{stats.posts_done}</span>
              <span className="stat-label">Выполнено</span>
            </div>
            <div className="stat-box">
              <span className="stat-num">{stats.documents_total}</span>
              <span className="stat-label">Мои документы</span>
            </div>
            <div className="stat-box">
              <span className="stat-num">{stats.documents_pending}</span>
              <span className="stat-label">На проверке</span>
            </div>
          </div>
          <div className="actions">
            <Link className="btn" to="/dashboard?mine=1">
              Мои обращения
            </Link>
            <Link className="btn btn-light" to="/posts/new">
              Подать обращение
            </Link>
          </div>
        </section>
      )}

      <section className="card">
        <p className="muted security-note">
          Демо-вход: логин <strong>demo</strong> / пароль <strong>demo1234</strong> (если загружены
          демо-данные при старте сервера).
        </p>
      </section>
    </>
  )
}
