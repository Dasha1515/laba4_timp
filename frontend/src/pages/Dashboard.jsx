import { useCallback, useEffect, useState } from 'react'
import { Link, useSearchParams } from 'react-router-dom'
import { api, getErrorMessage } from '../api/client'
import StatusBadge from '../components/StatusBadge'
import { useAuth } from '../context/AuthContext'
import { SERVICE_LABELS, SERVICE_OPTIONS, STATUS_OPTIONS } from '../constants/labels'
import { useToast } from '../context/ToastContext'

export default function Dashboard() {
  const { user } = useAuth()
  const { showToast } = useToast()
  const [searchParams, setSearchParams] = useSearchParams()
  const mineOnly = searchParams.get('mine') === '1'
  const [posts, setPosts] = useState([])
  const [page, setPage] = useState(1)
  const [pages, setPages] = useState(1)
  const [search, setSearch] = useState('')
  const [query, setQuery] = useState('')
  const [statusFilter, setStatusFilter] = useState('')
  const [serviceFilter, setServiceFilter] = useState('')
  const [loading, setLoading] = useState(true)

  const loadPosts = useCallback(async () => {
    setLoading(true)
    try {
      const params = {
        page,
        search: query || undefined,
        status: statusFilter || undefined,
        service_type: serviceFilter || undefined,
        mine_only: mineOnly || undefined,
      }
      const { data } = await api.get('/posts', { params })
      setPosts(data.items)
      setPages(data.pages)
    } catch (err) {
      showToast(getErrorMessage(err), 'error')
    } finally {
      setLoading(false)
    }
  }, [page, query, statusFilter, serviceFilter, mineOnly, showToast])

  useEffect(() => {
    loadPosts()
  }, [loadPosts])

  const onSearch = (e) => {
    e.preventDefault()
    setPage(1)
    setQuery(search.trim())
  }

  const onFilterChange = () => setPage(1)

  const setScope = (scope) => {
    setPage(1)
    setSearchParams((prev) => {
      const next = new URLSearchParams(prev)
      if (scope === 'mine') next.set('mine', '1')
      else next.delete('mine')
      return next
    })
  }

  const deletePost = async (postId, title) => {
    if (!window.confirm(`Удалить обращение «${title}»?`)) return
    try {
      await api.delete(`/posts/${postId}`)
      showToast('Обращение удалено', 'success')
      loadPosts()
    } catch (err) {
      showToast(getErrorMessage(err), 'error')
    }
  }

  const isOwn = (post) => post.author_id === user?.id

  return (
    <>
      <section className="card page-header">
        <div className="page-header-row">
          <h1>Реестр обращений</h1>
          <Link className="btn" to="/posts/new">
            + Подать обращение
          </Link>
        </div>
        <p className="muted">
          {mineOnly
            ? 'Показаны только ваши заявления.'
            : 'Все обращения пользователей портала. Свои можно изменить и удалить.'}
        </p>
        <form className="search-form" onSubmit={onSearch}>
          <input
            placeholder="Поиск по теме или тексту"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
          />
          <button className="btn" type="submit">
            Найти
          </button>
        </form>
        <div className="filters-row">
          <label>
            Обращения
            <select
              value={mineOnly ? 'mine' : 'all'}
              onChange={(e) => setScope(e.target.value)}
            >
              <option value="all">Все</option>
              <option value="mine">Только мои</option>
            </select>
          </label>
          <label>
            Статус
            <select
              value={statusFilter}
              onChange={(e) => {
                setStatusFilter(e.target.value)
                onFilterChange()
              }}
            >
              <option value="">Все</option>
              {STATUS_OPTIONS.map((o) => (
                <option key={o.value} value={o.value}>
                  {o.label}
                </option>
              ))}
            </select>
          </label>
          <label>
            Услуга
            <select
              value={serviceFilter}
              onChange={(e) => {
                setServiceFilter(e.target.value)
                onFilterChange()
              }}
            >
              <option value="">Все</option>
              {SERVICE_OPTIONS.map((o) => (
                <option key={o.value} value={o.value}>
                  {o.label}
                </option>
              ))}
            </select>
          </label>
        </div>
      </section>

      {loading ? (
        <section className="card">
          <p className="muted">Загрузка...</p>
        </section>
      ) : posts.length === 0 ? (
        <section className="card">
          <p className="muted">
            {mineOnly ? 'У вас пока нет обращений.' : 'Обращений не найдено.'}
          </p>
          <p>
            <Link className="btn" to="/posts/new">
              Подать обращение
            </Link>
          </p>
        </section>
      ) : (
        <ul className="post-list">
          {posts.map((post) => (
            <li key={post.id} className="card post-card">
              <div className="post-card-head">
                <h2>
                  <Link to={`/posts/${post.id}`}>{post.title}</Link>
                </h2>
                <div className="badges">
                  {isOwn(post) && <span className="badge badge-mine">Моё</span>}
                  <StatusBadge status={post.status} />
                  <span className="badge badge-service">{SERVICE_LABELS[post.service_type]}</span>
                </div>
              </div>
              <p className="excerpt">
                {post.content.slice(0, 160)}
                {post.content.length > 160 ? '…' : ''}
              </p>
              <p className="meta">
                Автор: {post.author?.username || '—'} · {new Date(post.created_at).toLocaleString()}
              </p>
              <div className="post-card-footer actions">
                <Link className="btn btn-light" to={`/posts/${post.id}`}>
                  Открыть
                </Link>
                {isOwn(post) && (
                  <Link className="btn" to={`/posts/${post.id}/edit`}>
                    Изменить
                  </Link>
                )}
                <button
                  className="btn btn-danger"
                  type="button"
                  onClick={() => deletePost(post.id, post.title)}
                >
                  Удалить
                </button>
              </div>
            </li>
          ))}
        </ul>
      )}

      <div className="pagination">
        <button className="btn btn-light" disabled={page <= 1} onClick={() => setPage((p) => p - 1)}>
          Назад
        </button>
        <span className="muted">
          Страница {page} из {pages}
        </span>
        <button className="btn btn-light" disabled={page >= pages} onClick={() => setPage((p) => p + 1)}>
          Вперёд
        </button>
      </div>
    </>
  )
}
